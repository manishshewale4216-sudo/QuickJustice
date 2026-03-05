// Main JS for QUICKJUSTICE frontend

// Helper to get CSRF token
function getCookie(name) {
  let cookieValue = null;
  if (document.cookie && document.cookie !== '') {
    const cookies = document.cookie.split(';');
    for (let i = 0; i < cookies.length; i++) {
      const cookie = cookies[i].trim();
      if (cookie.substring(0, name.length + 1) === (name + '=')) {
        cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
        break;
      }
    }
  }
  return cookieValue;
}

const csrftoken = getCookie('csrftoken');

// Expose togglePassword globally for HTML onclick
window.togglePassword = function (id) {
  const targetId = typeof id === 'string' ? id : 'password';
  const field = document.getElementById(targetId);
  if (field) {
    if (field.type === "password") {
      field.type = "text";
      field.classList.add("is-visible"); // Optional: logic to change icon if handled by CSS
    } else {
      field.type = "password";
      field.classList.remove("is-visible");
    }
  }
};

// Setup global AJAX settings for CSRF
$.ajaxSetup({
  beforeSend: function (xhr, settings) {
    if (!/^(GET|HEAD|OPTIONS|TRACE)$/i.test(settings.type) && !this.crossDomain) {
      xhr.setRequestHeader("X-CSRFToken", csrftoken);
    }
  }
});

const API_BASE = 'http://127.0.0.1:8000/api'; // Backend URL

// ✅ Initialize on page load
$(document).ready(function () {
  // Check if Swal is loaded
  if (typeof Swal === 'undefined') {
    console.warn('SweetAlert2 is not loaded. Alerts will fallback to native.');
  }

  // Check authentication for protected pages
  checkAuth();

  // Update Navbar Buttons based on Auth State
  updateNavButtons();

  // Load dashboard stats if on dashboard page
  const currentPage = window.location.pathname.split('/').pop();
  if (currentPage === 'dashboard.html') {
    loadStats();
  }
});

// Update Navbar Buttons (Login/Register/Logout/Dashboard)
function updateNavButtons() {
  const userEmail = sessionStorage.getItem('user_email');
  if (userEmail) {
    // User is logged in
    $('#loginNavBtn').hide();
    $('#registerNavBtn').hide();
    $('#dashboardNavBtn').show();
    $('#logoutNavBtn').show();
    $('#logoutNavBtn').fadeIn(200);
  } else {
    // User is not logged in
    $('#loginNavBtn').show();
    $('#registerNavBtn').show();
    $('#dashboardNavBtn').hide();
    $('#logoutNavBtn').hide();
  }
}

// Check if user is logged in (for protected pages)
function checkAuth() {
  const protectedPages = ['dashboard.html', 'complaint.html', 'AI analysis.html', 'setting.html', 'report.html', 'admin_panel.html'];
  const currentPage = window.location.pathname.split('/').pop();

  if (protectedPages.includes(currentPage)) {
    // Keep hidden for protected pages until auth is verified (CSS already hides it)
    $.ajax({
      url: `${API_BASE}/profile/`,
      type: 'GET',
      xhrFields: { withCredentials: true },
      success: function (user) {
        // Authentication successful - show content
        $('.main-content').fadeIn(300);
        sessionStorage.setItem('user_email', user.email);
        sessionStorage.setItem('user_name', user.full_name);
        $('.user-email').text(user.email);
        $('.user-name').text(user.full_name);
      },
      error: function (err) {
        // Clear any form data immediately
        $('form').trigger('reset');
        $('#full_name, #email, #mobile').val('');

        if (err.status === 401 || err.status === 403) {
          sessionStorage.clear();
          localStorage.clear();
          Swal.fire({
            icon: 'warning',
            title: 'Authentication Required',
            text: 'Your session has expired or you are not logged in. Please login to access this page.',
            confirmButtonText: 'Login Now'
          }).then(() => {
            window.location.href = 'login.html';
          });
        } else if (err.status === 0) {
          Swal.fire({
            icon: 'error',
            title: 'Connection Error',
            text: 'Cannot connect to the server. Please ensure the backend is running.'
          });
        }
      }
    });
  } else {
    // For non-protected pages, show content immediately
    $('.main-content').show();
  }
}

// Logout function with confirmation
function handleLogout(skipConfirm = false) {
  const performLogout = () => {
    $.ajax({
      url: `${API_BASE}/auth/logout/`,
      type: 'POST',
      xhrFields: { withCredentials: true },
      success: function () {
        sessionStorage.clear();
        Swal.fire({
          icon: 'success',
          title: 'Logged Out',
          text: 'You have been securely logged out.',
          timer: 1500,
          showConfirmButton: false
        }).then(() => {
          window.location.href = 'login.html';
        });
      },
      error: function (err) {
        console.error('Logout error:', err);
        sessionStorage.clear();
        Swal.fire({
          icon: 'warning',
          title: 'Session Cleared',
          text: 'You have been logged out locally.',
          timer: 1500,
          showConfirmButton: false
        }).then(() => {
          window.location.href = 'login.html';
        });
      }
    });
  };

  if (!skipConfirm) {
    Swal.fire({
      title: 'Logout?',
      text: "Are you sure you want to sign out?",
      icon: 'question',
      showCancelButton: true,
      confirmButtonColor: '#3085d6',
      cancelButtonColor: '#d33',
      confirmButtonText: 'Yes, Logout'
    }).then((result) => {
      if (result.isConfirmed) {
        performLogout();
      }
    });
  } else {
    performLogout();
  }
}

// Expose logout function globally
window.handleLogout = handleLogout;

$(function () {
  // File upload preview
  // File upload preview with Remove option
  window.selectedEvidenceFiles = [];

  $(document).on('change', '#evidence', function (e) {
    const files = Array.from(e.target.files);
    // Combine new files with existing ones (or replace? Assuming replace behavior for standard input, but allow adding if we want)
    // For standard "input" behavior, it replaces. But to be useful with "remove", we often want to build a collection.
    // Let's assume we ADD to the existing list to allow multiple batches.
    const allowed = ['image/png', 'image/jpg', 'image/jpeg', 'application/pdf', 'video/mp4'];

    // Clear preview only if we want to reset (but here we append)
    // Actually, standard input behavior is "replace". If users want to add, they usually expect "replace" unless it's a special widget.
    // However, if I select 5 files, and want to remove 1, I need to keep the 4.
    // Let's support "Append" behavior because that's more user friendly for "multiple img putting".

    files.forEach(f => {
      if (allowed.includes(f.type)) {
        window.selectedEvidenceFiles.push(f);
        renderPreview(f, window.selectedEvidenceFiles.length - 1);
      } else {
        // Optional: Show error for unsupported files
      }
    });

    // Reset input value so identical files can be selected again if needed
    $(this).val('');
  });

  function renderPreview(file, index) {
    const $preview = $('#uploadPreview');
    const wrapper = $('<div class="position-relative d-inline-block me-2 mt-2" data-index="' + index + '"></div>');

    // Remove Button
    const removeBtn = $('<button type="button" class="btn btn-danger btn-sm p-0 rounded-circle position-absolute top-0 end-0 translate-middle">')
      .css({ width: '20px', height: '20px', lineHeight: '18px', zIndex: 10 })
      .html('&times;')
      .on('click', function () {
        // Remove logic
        const idx = $(this).parent().index(); // Get current index in DOM (which matches array because we append)
        // Wait, array splicing changes indices. Better to filter or rebuild.
        // Simplest: Remove from DOM, and remove from array by filtering out THIS file object.
        // But duplicate files?
        // Let's just remove by index if we re-render or handle carefully.
        // EASIER: Re-render everything on change? No, inefficient.
        // Let's remove the element and remove the file from the array.

        // Actually, finding by object reference is safest if we don't duplicates.
        const fileToRemove = file;
        const actualIndex = window.selectedEvidenceFiles.indexOf(fileToRemove);
        if (actualIndex > -1) {
          window.selectedEvidenceFiles.splice(actualIndex, 1);
          $(this).parent().remove();
        }
      });

    if (file.type.startsWith('image/')) {
      const reader = new FileReader();
      reader.onload = function (ev) {
        $('<img>').attr('src', ev.target.result)
          .addClass('img-thumbnail')
          .css({ 'max-height': '150px', 'object-fit': 'cover' })
          .appendTo(wrapper);
        removeBtn.appendTo(wrapper);
        wrapper.appendTo($preview);
      };
      reader.readAsDataURL(file);
    } else {
      const fileBlock = $('<div class="badge bg-secondary p-2 d-flex align-items-center">')
        .text(file.name)
        .css('height', '40px');
      fileBlock.appendTo(wrapper);
      removeBtn.appendTo(wrapper);
      wrapper.appendTo($preview);
    }
  }

  // Complaint Submit
  // Pre-fill user details disabled as per user request (fields should be empty by default)
  /*
  if ($('#complaintForm').length) {
    $.ajax({
      url: `${API_BASE}/profile/`,
      type: 'GET',
      xhrFields: { withCredentials: true },
      success: function (user) {
        $('#full_name').val(user.full_name);
        $('#email').val(user.email);
        $('#mobile').val(user.mobile);
      },
      error: function (err) {
        console.warn('Could not fetch profile:', err);
        // Clear form fields if user is not logged in
        $('#full_name').val('');
        $('#email').val('');
        $('#mobile').val('');
      }
    });
  }
  */

  // Pincode Auto-lookup
  $(document).on('input', '#pincode', function () {
    const pincode = $(this).val();
    if (pincode.length === 6 && /^\d+$/.test(pincode)) {
      // Show loading state (optional)
      $('#city').attr('placeholder', 'Fetching...');

      $.get(`https://api.postalpincode.in/pincode/${pincode}`, function (data) {
        if (data && data[0].Status === 'Success') {
          const details = data[0].PostOffice[0];
          const city = details.District; // Or Block/Region
          const state = details.State;

          $('#city').val(city);

          // Try to match state in dropdown
          // Helper to match loosely
          $('#state option').each(function () {
            if ($(this).text().toLowerCase() === state.toLowerCase()) {
              $(this).prop('selected', true);
            }
          });
        } else {
          // Invalid pincode
          // Swal.fire('Error', 'Invalid Pincode', 'error');
        }
        $('#city').attr('placeholder', 'Your city');
      }).fail(function () {
        $('#city').attr('placeholder', 'Your city');
      });
    }
  });

  $(document).on('submit', '#complaintForm', function (e) {
    e.preventDefault();
    const $btn = $('#submitComplaint');
    const originalText = $btn.html();
    $btn.prop('disabled', true).html('<i class="fas fa-spinner fa-spin"></i> Uploading...');

    // Show loading SweetAlert
    Swal.fire({
      title: 'Submitting Complaint',
      text: 'Please wait while we upload evidence and process AI analysis...',
      allowOutsideClick: false,
      didOpen: () => {
        Swal.showLoading();
      }
    });

    let formData = new FormData(this);

    // Append evidence files from our custom array
    formData.delete('evidence_files'); // Clear input's default files
    if (window.selectedEvidenceFiles && window.selectedEvidenceFiles.length > 0) {
      window.selectedEvidenceFiles.forEach(file => {
        formData.append('evidence_files', file);
      });
    }

    $.ajax({
      url: `${API_BASE}/complaints/`,
      type: 'POST',
      data: formData,
      processData: false,
      contentType: false,
      xhrFields: { withCredentials: true },
      success: function (response) {
        console.log('Complaint submitted:', response);
        $btn.prop('disabled', false).html(originalText);

        $('#complaintResult').html('<div class="alert alert-success">Complaint Submitted! Redirecting...</div>');

        Swal.fire({
          icon: 'success',
          title: 'Complaint Filed Successfully!',
          text: `Your Complaint ID is ${response.id}. Redirecting to AI Analysis...`,
          timer: 2000,
          showConfirmButton: false
        }).then(() => {
          $('#complaintForm')[0].reset();
          $('#uploadPreview').empty();
          window.location.href = 'AI%20analysis.html';
        });
      },
      error: function (err) {
        $btn.prop('disabled', false).html(originalText);
        console.error('Complaint error:', err);
        let errorMsg = 'Error submitting complaint.';
        if (err.status === 401) errorMsg = 'You must be logged in.';
        else if (err.responseJSON && err.responseJSON.detail) errorMsg = err.responseJSON.detail;
        else if (err.responseText) errorMsg = err.responseText;

        $('#complaintResult').html('<div class="alert alert-danger">' + errorMsg + '</div>');
        Swal.fire({
          icon: 'error',
          title: 'Submission Failed',
          text: errorMsg
        });
      }
    });
  });

  // Load Stats
  if ($('#loadStats').length || $('#totalComplaints').length) {
    loadStats();
  }

  function loadStats() {
    $.ajax({
      url: `${API_BASE}/dashboard/stats/`,
      type: 'GET',
      xhrFields: { withCredentials: true },
      success: function (data) {
        $('#totalComplaints').text(data.total_complaints || 0);
        $('#generatedReports').text(data.generated_reports || 0);
        $('#pendingCount').text(data.pending_count || 0);
      },
      error: function (err) {
        $('#totalComplaints').text('--');
        $('#generatedReports').text('--');
        $('#pendingCount').text('--');
      }
    });
  }

  // Load Reports
  if ($('#reportsList').length) {
    loadReports();
  }

  function loadReports() {
    const $list = $('#reportsList');
    // $list.html('<div class="text-center"><div class="spinner-border text-primary"></div></div>');

    $.ajax({
      url: `${API_BASE}/reports/`,
      type: 'GET',
      xhrFields: { withCredentials: true },
      success: function (data) {
        $list.empty();
        $('#reportCountBadge').text('Total: ' + (data ? data.length : 0));

        if (!data || data.length === 0) {
          $list.html('<div class="alert alert-info text-center"><h5>No Reports Found</h5><p>Submit a complaint to generate AI analysis.</p><a href="complaint.html" class="btn btn-primary mt-2">File Complaint</a></div>');
          return;
        }

        data.forEach(function (item) {
          const statusBadge = item.status === 'completed' ? 'success' : item.status === 'analyzing' ? 'warning' : 'secondary';
          const createdDate = new Date(item.created_at).toLocaleString();

          let cardHTML = `
            <div class="card mb-4 shadow-sm">
              <div class="card-header bg-primary text-white d-flex justify-content-between align-items-center">
                <h5 class="mb-0">
                  <i class="fas fa-file-alt"></i> Complaint #${item.id} - ${item.category}
                </h5>
                <div>
                  <span class="badge bg-${statusBadge} me-2">${item.status.toUpperCase()}</span>
                  <button class="btn btn-sm btn-danger delete-btn" data-id="${item.id}" title="Delete Complaint">
                    <i class="fas fa-trash"></i>
                  </button>
                </div>
              </div>
              <div class="card-body">
                <p><strong><i class="fas fa-calendar"></i> Submitted:</strong> ${createdDate}</p>
                <div class="border p-3 bg-light mb-3">${item.description}</div>
          `;

          if (item.report) {
            cardHTML += `
              <hr>
              <h6 class="text-success"><i class="fas fa-robot"></i> AI Analysis Result:</h6>
              <div class="border p-3 bg-light mb-3">
                <pre style="white-space: pre-wrap; font-family: inherit;">${item.report.analysis_result}</pre>
              </div>
              <h6 class="text-danger"><i class="fas fa-gavel"></i> Recommended Charges:</h6>
              <div class="border p-3 bg-light mb-3">
                <pre style="white-space: pre-wrap; font-family: inherit;">${item.report.recommended_charges}</pre>
              </div>
              <div class="d-grid gap-2">
                <button class="btn btn-lg btn-primary view-letter-btn" 
                        data-complaint-id="${item.id}" 
                        data-category="${item.category}">
                  <i class="fas fa-file-alt"></i> View Professional Legal Letter (A4)
                </button>

              </div>
            `;
          } else {
            cardHTML += '<div class="alert alert-warning mt-3"><i class="fas fa-hourglass-half"></i> AI Analysis is being processed...</div>';
          }
          cardHTML += '</div></div>';
          $list.append(cardHTML);
        });

        // Event Handlers
        setTimeout(function () {
          // View Letter
          $(document).off('click', '.view-letter-btn').on('click', '.view-letter-btn', function (e) {
            e.preventDefault();
            const complaintId = parseInt($(this).data('complaint-id'));
            const category = $(this).data('category');
            const complaint = data.find(c => c.id === complaintId);
            if (complaint && complaint.report && complaint.report.legal_letter) {
              viewLetter(complaint.report.legal_letter, { id: complaintId, category: category });
            } else {
              Swal.fire({ icon: 'error', title: 'Not Available', text: 'Legal letter not found.' });
            }
          });


        }, 100);
      },
      error: function (err) {
        $('#reportsList').html('<div class="alert alert-danger">Error loading reports.</div>');
      }
    });
  }

  // Delete Complaint
  $(document).on('click', '.delete-btn', function (e) {
    e.preventDefault();
    const complaintId = $(this).data('id');

    Swal.fire({
      title: 'Delete Complaint?',
      text: "This action cannot be undone!",
      icon: 'warning',
      showCancelButton: true,
      confirmButtonColor: '#d33',
      cancelButtonColor: '#3085d6',
      confirmButtonText: 'Yes, delete it!'
    }).then((result) => {
      if (result.isConfirmed) {
        $.ajax({
          url: `${API_BASE}/complaints/${complaintId}/`,
          type: 'DELETE',
          xhrFields: { withCredentials: true },
          success: function (res) {
            Swal.fire('Deleted!', 'Complaint has been deleted.', 'success');
            loadReports();
            if (typeof loadStats === 'function') loadStats();
          },
          error: function (err) {
            Swal.fire('Error!', 'Failed to delete complaint.', 'error');
          }
        });
      }
    });
  });

  // Auth: Login
  $('#loginForm').on('submit', function (e) {
    e.preventDefault();
    const email = $('input[name="email"]').val();
    const password = $('input[name="password"]').val();
    const $btn = $('#loginBtn');

    $btn.prop('disabled', true).text('Signing in...');

    $.ajax({
      url: `${API_BASE}/auth/login/`,
      type: 'POST',
      data: { email: email, password: password },
      xhrFields: { withCredentials: true },
      success: function (res) {
        sessionStorage.setItem('user_email', res.email || email);
        sessionStorage.setItem('user_role', res.role || 'user');

        Swal.fire({
          icon: 'success',
          title: 'Welcome Back!',
          text: 'Login successful. Redirecting...',
          timer: 1500,
          showConfirmButton: false
        }).then(() => {
          window.location.href = 'dashboard.html';
        });
      },
      error: function (err) {
        $btn.prop('disabled', false).text('Continue');
        let errorMsg = 'Invalid credentials.';
        if (err.responseJSON && err.responseJSON.error) errorMsg = err.responseJSON.error;
        Swal.fire({ icon: 'error', title: 'Login Failed', text: errorMsg });
      }
    });
  });

  // Auth: Register
  $('#registerForm').on('submit', function (e) {
    e.preventDefault();
    const password = $('input[name="password"]').val();
    const confirmPass = $('#confirm_password').val();

    if (password !== confirmPass) {
      Swal.fire({ icon: 'error', title: 'Mismatch', text: 'Passwords do not match!' });
      return;
    }

    const $btn = $('#registerBtn');
    $btn.prop('disabled', true).text('Creating account...');

    const data = {
      email: $('input[name="email"]').val(),
      password: password,
      full_name: $('input[name="full_name"]').val(),
      mobile: $('input[name="mobile"]').val()
    };

    $.ajax({
      url: `${API_BASE}/auth/register/`,
      type: 'POST',
      data: data,
      success: function (res) {
        Swal.fire({
          icon: 'success',
          title: 'Account Created',
          text: 'Registration successful! Please login.',
          confirmButtonText: 'Go to Login'
        }).then(() => {
          window.location.href = 'login.html';
        });
      },
      error: function (err) {
        $btn.prop('disabled', false).text('Create Account');
        let errorMsg = 'Please check your details and try again.';

        if (err.responseJSON) {
          // Check for specific field errors common in DRF
          if (err.responseJSON.email) errorMsg = err.responseJSON.email[0];
          else if (err.responseJSON.mobile) errorMsg = err.responseJSON.mobile[0];
          else if (err.responseJSON.password) errorMsg = err.responseJSON.password[0];
          else if (err.responseJSON.non_field_errors) errorMsg = err.responseJSON.non_field_errors[0];
          else if (err.responseJSON.detail) errorMsg = err.responseJSON.detail;
          else if (err.responseJSON.error) errorMsg = err.responseJSON.error;
          else {
            // Fallback: grab the first error found
            const keys = Object.keys(err.responseJSON);
            if (keys.length > 0) {
              errorMsg = `${keys[0]}: ${err.responseJSON[keys[0]]}`;
            }
          }
        }

        Swal.fire({ icon: 'error', title: 'Registration Failed', text: errorMsg });
      }
    });
  });

  // Dark Mode
  $('#darkToggle').on('click', function () {
    $('html').toggleClass('dark');
    $(this).text($('html').hasClass('dark') ? 'Light' : 'Dark');
  });

  // Sidebar Toggle
  $('#sidebarCollapse').on('click', function () {
    $('.sidebar').toggleClass('active');
    $('.main-content').toggleClass('active');
    $('#sidebarOverlay').toggleClass('active');
  });

  $('#sidebarOverlay').on('click', function () {
    $('.sidebar').removeClass('active');
    $('.main-content').removeClass('active');
    $(this).removeClass('active');
  });

  // Close Sidebar Button
  $(document).on('click', '#sidebarClose', function () {
    $('.sidebar').removeClass('active');
    $('.main-content').removeClass('active');
    $('#sidebarOverlay').removeClass('active');
  });

  // Quick Submit (Stub)
  $('#quickSubmit').on('click', function () {
    Swal.fire({ icon: 'info', title: 'Info', text: 'Please use the full complaint form for now.' });
  });

  // Contact Form
  $('#contactForm').on('submit', function (e) {
    e.preventDefault();
    const $btn = $('#contactSubmit');
    $btn.prop('disabled', true).text('Sending...');

    $.ajax({
      url: `${API_BASE}/contact/`,
      type: 'POST',
      data: {
        name: $('input[name="name"]').val(),
        email: $('input[name="email"]').val(),
        message: $('textarea[name="message"]').val() // Removed subject
      },
      success: function (res) {
        Swal.fire('Sent!', 'Message sent successfully. We will contact you shortly.', 'success');
        $('#contactForm')[0].reset();
        $btn.prop('disabled', false).text('Send');
      },
      error: function (err) {
        Swal.fire('Error', 'Failed to send message.', 'error');
        $btn.prop('disabled', false).text('Send');
      }
    });
  });

  // --- SETTINGS PAGE LOGIC ---

  // 1. Password Change
  $('#passwordChangeForm').on('submit', function (e) {
    e.preventDefault();
    const currentPass = $('input[name="current_password"]').val();
    const newPass = $('input[name="new_password"]').val();
    const confirmPass = $('input[name="confirm_new_password"]').val();

    if (newPass !== confirmPass) {
      Swal.fire({ icon: 'error', title: 'Mismatch', text: 'New passwords do not match!' });
      return;
    }

    const $btn = $(this).find('button[type="submit"]');
    const originalText = $btn.html();
    $btn.prop('disabled', true).html('<i class="fas fa-spinner fa-spin"></i> Updating...');

    $.ajax({
      url: `${API_BASE}/auth/password_change/`,
      type: 'POST',
      data: { current_password: currentPass, new_password: newPass },
      xhrFields: { withCredentials: true },
      success: function (res) {
        $btn.prop('disabled', false).html(originalText);
        Swal.fire({
          icon: 'success',
          title: 'Password Updated',
          text: 'Your password has been changed successfully.',
          timer: 2000
        });
        $('#passwordChangeForm')[0].reset();
      },
      error: function (err) {
        $btn.prop('disabled', false).html(originalText);
        let msg = 'Failed to update password.';
        if (err.responseJSON && err.responseJSON.current_password) msg = err.responseJSON.current_password[0];
        Swal.fire({ icon: 'error', title: 'Error', text: msg });
      }
    });
  });

  // 2. Delete Account
  $('#deleteAccountBtn').on('click', function () {
    Swal.fire({
      title: 'Are you absolutely sure?',
      text: "This action cannot be undone. All your data will be permanently deleted.",
      icon: 'warning',
      showCancelButton: true,
      confirmButtonColor: '#d33',
      cancelButtonColor: '#3085d6',
      confirmButtonText: 'Yes, delete my account'
    }).then((result) => {
      if (result.isConfirmed) {
        $.ajax({
          url: `${API_BASE}/auth/delete_account/`,
          type: 'DELETE',
          xhrFields: { withCredentials: true },
          success: function () {
            Swal.fire(
              'Deleted!',
              'Your account has been deleted.',
              'success'
            ).then(() => {
              window.location.href = 'register.html';
            });
          },
          error: function (err) {
            Swal.fire('Error', 'Failed to delete account.', 'error');
          }
        });
      }
    });
  });

  // 3. Dark Mode Switch (Sync with global)
  if ($('html').hasClass('dark')) {
    $('#darkModeSwitch').prop('checked', true);
  }

  $('#darkModeSwitch').on('change', function () {
    $('html').toggleClass('dark');
    // Save preference (optional implementation)
    // localStorage.setItem('theme', $('html').hasClass('dark') ? 'dark' : 'light');
  });

  // --- END SETTINGS LOGIC ---

  // Navigation
  $('a[href^="#"]').on('click', function (e) {
    // Only smooth scroll if it's NOT a tab toggle
    if ($(this).attr('data-bs-toggle') !== 'list') {
      const target = $(this.getAttribute('href'));
      if (target.length) {
        e.preventDefault();
        $('html,body').animate({ scrollTop: target.offset().top - 70 }, 500);
      }
    }
  });

  $(window).on('scroll', function () {
    if ($(window).scrollTop() > 400) $('#backTop').fadeIn(); else $('#backTop').fadeOut();
  });
  $('#backTop').on('click', function () { $('html,body').animate({ scrollTop: 0 }, 400); });
});

// Global logout function
function handleLogout(skipConfirm = false) {
  const performLogout = () => {
    $.ajax({
      url: `${API_BASE}/auth/logout/`,
      type: 'POST',
      xhrFields: { withCredentials: true },
      success: function () {
        sessionStorage.clear();
        localStorage.clear();
        Swal.fire({
          icon: 'success',
          title: 'Logged Out',
          text: 'You have been securely logged out.',
          timer: 1500,
          showConfirmButton: false
        }).then(() => {
          // Update navbar buttons immediately
          $('#logoutNavBtn').hide();
          $('#loginNavBtn').fadeIn(300);
          $('#registerNavBtn').fadeIn(300);

          // Redirect to login page with logout parameter to clear form
          window.location.href = 'login.html?logout=true';
        });
      },
      error: function (err) {
        console.error('Logout error:', err);
        sessionStorage.clear();
        localStorage.clear();
        Swal.fire({
          icon: 'warning',
          title: 'Session Cleared',
          text: 'You have been logged out locally.',
          timer: 1500,
          showConfirmButton: false
        }).then(() => {
          // Update navbar buttons immediately
          $('#logoutNavBtn').hide();
          $('#loginNavBtn').fadeIn(300);
          $('#registerNavBtn').fadeIn(300);

          // Redirect to login page with logout parameter to clear form
          window.location.href = 'login.html?logout=true';
        });
      }
    });
  };

  if (!skipConfirm) {
    Swal.fire({
      title: 'Logout?',
      text: "Are you sure you want to sign out?",
      icon: 'question',
      showCancelButton: true,
      confirmButtonColor: '#3085d6',
      cancelButtonColor: '#d33',
      confirmButtonText: 'Yes, Logout'
    }).then((result) => {
      if (result.isConfirmed) {
        performLogout();
      }
    });
  } else {
    performLogout();
  }
}
