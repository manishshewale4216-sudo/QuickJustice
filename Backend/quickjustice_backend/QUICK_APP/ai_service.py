try:
    import openai
except ImportError:
    openai = None

from django.conf import settings
import json

# Placeholder for API key, ideally from settings/env
# openai.api_key = settings.OPENAI_API_KEY 

def generate_legal_report(complaint_text, complaint_obj=None):
    """
    Generates a comprehensive legal report based on ALL complaint data using OpenAI.
    Returns a dictionary with 'analysis', 'charges', and formatted 'letter'.
    """
    from datetime import datetime
    
    try:
        # Extract all available complaint data
        if complaint_obj:
            category = complaint_obj.category or "Cyber Crime"
            incident_date = complaint_obj.incident_date.strftime('%B %d, %Y') if complaint_obj.incident_date else 'Not specified'
            incident_time = complaint_obj.incident_time.strftime('%I:%M %p') if complaint_obj.incident_time else 'Not specified'
            platform = complaint_obj.platform_name or 'Not specified'
            amount_lost = f"₹{complaint_obj.amount_lost:,.2f}" if complaint_obj.amount_lost else 'Not applicable'
            
            # Suspect details
            suspect_name = complaint_obj.suspect_name or 'Unknown'
            suspect_contact = complaint_obj.suspect_contact or 'Not available'
            suspect_account = complaint_obj.suspect_account_details or 'Not available'
            
            # Location
            location = f"{complaint_obj.complainant_city}, {complaint_obj.complainant_state}" if complaint_obj.complainant_city else 'Not specified'
        else:
            category = "Cyber Crime"
            incident_date = incident_time = platform = amount_lost = 'Not specified'
            suspect_name = 'Unknown'
            suspect_contact = suspect_account = location = 'Not available'
        
        # Check if API key is set (you might need to set it in settings.py)
        if openai and hasattr(settings, 'OPENAI_API_KEY') and settings.OPENAI_API_KEY:
            openai.api_key = settings.OPENAI_API_KEY
            
            # Build comprehensive prompt with ALL data
            prompt = f"""
            Analyze the following cyber crime complaint and provide a detailed legal report.
            
            COMPLAINT DETAILS:
            Category: {category}
            Date of Incident: {incident_date}
            Time of Incident: {incident_time}
            Platform/Website: {platform}
            Financial Loss: {amount_lost}
            Location: {location}
            
            INCIDENT DESCRIPTION:
            {complaint_text}
            
            SUSPECT INFORMATION:
            Name: {suspect_name}
            Contact: {suspect_contact}
            Account Details: {suspect_account}
            
            Please provide:
            1. A detailed analysis of this specific case considering all the above information
            2. Identify applicable sections under Indian IT Act 2000, IPC, and other relevant laws
            3. Recommend specific legal steps based on the case facts
            
            Format the output strictly as JSON with keys: "analysis_result" (detailed text summary) and "charges" (list of applicable law sections).
            """
            
            response = openai.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a legal expert in Indian Cyber Laws specializing in IT Act 2000 and IPC."},
                    {"role": "user", "content": prompt}
                ]
            )
            
            content = response.choices[0].message.content
            # Basic parsing if JSON is returned
            try:
                data = json.loads(content)
                analysis = data.get("analysis_result", content)
                charges = data.get("charges", [])
            except json.JSONDecodeError:
                analysis = content
                charges = ["Dependent on analysis"]
                
        else:
            # INTELLIGENT mock response based on actual complaint data
            analysis_parts = [
                f"Based on the detailed analysis of the complaint, this is a case of {category}."
            ]
            
            # Add incident specifics
            if complaint_obj and complaint_obj.incident_date:
                analysis_parts.append(f"The incident occurred on {incident_date}" + (f" at {incident_time}" if incident_time != 'Not specified' else "") + ".")
            
            # Add platform details
            if platform != 'Not specified':
                analysis_parts.append(f"The crime was perpetrated through {platform}.")
            
            # Add financial loss
            if amount_lost != 'Not applicable':
                analysis_parts.append(f"The victim has suffered a financial loss of {amount_lost}.")
            
            # Add suspect info
            if suspect_name != 'Unknown':
                analysis_parts.append(f"The suspect has been identified as {suspect_name}.")
                if suspect_contact != 'Not available':
                    analysis_parts.append(f"Suspect contact details: {suspect_contact}.")
                if suspect_account != 'Not available':
                    analysis_parts.append(f"Suspect account information: {suspect_account}.")
            
            # Add legal analysis based on category
            analysis_parts.append("\nAccording to Indian cyber laws, this case attracts the following provisions:")
            
            # Dynamic charges based on category and details
            charges = []
            category_lower = category.lower()
            
            if 'fraud' in category_lower or 'scam' in category_lower or 'cheating' in category_lower:
                charges.extend([
                    "Section 66D IT Act 2000 - Punishment for cheating by personation using computer resource",
                    "IPC Section 420 - Cheating and dishonestly inducing delivery of property"
                ])
                if amount_lost != 'Not applicable':
                    charges.append("Section 66C IT Act 2000 - Identity theft (if applicable)")
            
            if 'harassment' in category_lower or 'stalking' in category_lower:
                charges.extend([
                    "Section 67 IT Act 2000 - Publishing or transmitting obscene material in electronic form",
                    "IPC Section 354D - Stalking",
                    "IPC Section 509 - Word, gesture or act intended to insult the modesty of a woman"
                ])
            
            if 'hacking' in category_lower or 'unauthorized' in category_lower or 'data' in category_lower:
                charges.extend([
                    "Section 66 IT Act 2000 - Computer related offences",
                    "Section 43 IT Act 2000 - Penalty for damage to computer system"
                ])
            
            if 'phishing' in category_lower or 'identity' in category_lower:
                charges.extend([
                    "Section 66C IT Act 2000 - Identity theft",
                    "Section 66D IT Act 2000 - Cheating by personation using computer resource"
                ])
            
            if 'defamation' in category_lower or 'fake' in category_lower:
                charges.append("IPC Section 500 - Defamation")
            
            # Default charges if none matched
            if not charges:
                charges = [
                    "Section 66 IT Act 2000 - Computer related offences",
                    "IPC Section 420 - Cheating (if applicable)",
                    "Other relevant provisions based on detailed investigation"
                ]
            
            analysis = " ".join(analysis_parts)
            
        # Create formatted legal letter with ALL available complaint data
        today = datetime.now().strftime("%B %d, %Y")
        
        # Use complainant details from form if provided, otherwise use user profile
        if complaint_obj:
            comp_name = complaint_obj.complainant_name if complaint_obj.complainant_name else complaint_obj.user.full_name
            comp_email = complaint_obj.complainant_email if complaint_obj.complainant_email else complaint_obj.user.email
            comp_mobile = complaint_obj.complainant_mobile if complaint_obj.complainant_mobile else complaint_obj.user.mobile
            
            # Full address
            comp_city = complaint_obj.complainant_city or "Not provided"
            comp_state = complaint_obj.complainant_state or "Not provided"
            comp_pincode = complaint_obj.complainant_pincode or "Not provided"
            full_address = f"{comp_city}, {comp_state} - {comp_pincode}"
            
            # Incident details
            comp_category = complaint_obj.category
            comp_date = complaint_obj.incident_date.strftime('%B %d, %Y') if complaint_obj.incident_date else 'Not specified'
            comp_time = complaint_obj.incident_time.strftime('%I:%M %p') if complaint_obj.incident_time else 'Not specified'
            comp_platform = complaint_obj.platform_name or 'Not specified'
            comp_amount = f"₹{complaint_obj.amount_lost:,.2f}" if complaint_obj.amount_lost else None
            
            # Suspect details
            comp_suspect_name = complaint_obj.suspect_name or None
            comp_suspect_contact = complaint_obj.suspect_contact or None
            comp_suspect_account = complaint_obj.suspect_account_details or None
            
            # Evidence
            evidence_file = "Evidence file attached" if complaint_obj.evidence_file else "No evidence file uploaded"
        else:
            comp_name = "[Name]"
            comp_email = "[Email]"
            comp_mobile = "[Mobile]"
            full_address = "[Address]"
            comp_category = "Cyber Crime"
            comp_date = comp_time = comp_platform = "Not specified"
            comp_amount = None
            comp_suspect_name = comp_suspect_contact = comp_suspect_account = None
            evidence_file = "No evidence"
        
        letter_body = f"""To,
The Cyber Crime Officer,
Cyber Crime Investigation Cell

Date: {today}

Subject: Formal Complaint Regarding {comp_category}

Respected Sir/Madam,

I wish to file a formal complaint regarding a cyber crime incident that I have been a victim of.

------------------------------------------------------------
COMPLAINANT DETAILS:
------------------------------------------------------------
Name: {comp_name}
Email: {comp_email}
Mobile: {comp_mobile}
Address: {full_address}

------------------------------------------------------------
INCIDENT DETAILS:
------------------------------------------------------------
Crime Type: {comp_category}
Date of Incident: {comp_date}
Time of Incident: {comp_time}
Platform/Website Involved: {comp_platform}"""

        if comp_amount:
            letter_body += f"\nFinancial Loss: {comp_amount}"
        
        letter_body += f"""
Evidence: {evidence_file}

DETAILED DESCRIPTION OF INCIDENT:
{complaint_text}
"""

        # Add suspect information if available
        if comp_suspect_name or comp_suspect_contact or comp_suspect_account:
            letter_body += """
------------------------------------------------------------
SUSPECT INFORMATION:
------------------------------------------------------------"""
            if comp_suspect_name:
                letter_body += f"\nSuspect Name: {comp_suspect_name}"
            if comp_suspect_contact:
                letter_body += f"\nSuspect Contact: {comp_suspect_contact}"
            if comp_suspect_account:
                letter_body += f"\nSuspect Account Details: {comp_suspect_account}"
            letter_body += "\n"

        letter_body += f"""
------------------------------------------------------------
AI-POWERED LEGAL ANALYSIS:
------------------------------------------------------------
{analysis}

APPLICABLE LEGAL PROVISIONS:"""
        
        for i, charge in enumerate(charges if isinstance(charges, list) else json.loads(charges), 1):
            letter_body += f"\n{i}. {charge}"
        
        letter_body += f"""

------------------------------------------------------------
PRAYER:
------------------------------------------------------------
I humbly request your office to:
1. Register an FIR under the applicable sections mentioned above
2. Conduct a thorough and expeditious investigation into this matter
3. Take appropriate legal action against the perpetrators
4. Assist in recovery of lost funds (if applicable)
5. Ensure justice is served to prevent such crimes in future

I am willing to fully cooperate with the investigation and provide any additional information, documents, or assistance as required by your office.

Thanking you in anticipation of prompt action.

Yours faithfully,

{comp_name}
Email: {comp_email}
Mobile: {comp_mobile}
Date: {today}
"""
        
        return {
            "analysis_result": analysis,
            "recommended_charges": json.dumps(charges) if isinstance(charges, list) else charges,
            "legal_letter": letter_body
        }
            
    except Exception as e:
        return {
            "analysis_result": f"Error generating report: {str(e)}",
            "recommended_charges": "[]",
            "legal_letter": "Error generating legal letter. Please contact administrator."
        }
