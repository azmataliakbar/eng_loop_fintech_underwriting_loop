# -*- coding: utf-8 -*-
import os
import json
import time
import socket
from datetime import datetime
import google.generativeai as genai
import gmail_mcp

socket.setdefaulttimeout(60)

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

def load_progress(progress_file):
    if os.path.exists(progress_file):
        with open(progress_file, 'r') as f:
            return json.load(f)
    return None

def save_progress(progress_file, state):
    with open(progress_file, 'w') as f:
        json.dump(state, f, indent=2)

def generate_underwriting_reply(progress_file, incoming_body, requested_rate, stage):
    """
    THE MAKER AGENT:
    Generates dynamic financial proposals, structured Human Gate notices, 
    bank manager approvals, or loan closing confirmations.
    """
    api_key = os.environ.get('GEMINI_API_KEY')
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-2.5-flash')
    
    if stage == 'INITIAL_OFFER':
        instruction = (
            "You are Wahiba Kiran, an automated FinTech Underwriting Bot for Beta Capital Group. "
            "Zia Khan has submitted credit application #FT-UNDER-5001 requesting a $50,000 credit line with $150k income and $4,500 debt. "
            "Draft a short, 2-to-3 sentence response. "
            "State that his Debt-to-Income (DTI) ratio is 36.0%, which exceeds our 30% limit for a full $50,000 line. "
            "Offer a scaled-down corporate credit limit of exactly $35,000 at a standard 7.5% interest rate. "
            "State clearly: 'We can authorize a maximum corporate credit line of $35,000 only.' "
            "Ask him to reply to accept. "
            "Sign simply as Wahiba Kiran."
        )
    elif stage == 'HUMAN_GATE_ESCALATION':
        instruction = (
            "You are Wahiba Kiran, an automated FinTech Underwriting Bot for Beta Capital Group. "
            "Zia Khan has requested an interest rate of 4.5% on his $35,000 credit line. "
            "This has programmatically triggered our Human Gate because our AI bottom floor is 5.0%. "
            "Draft a short, 2-to-3 sentence notification. "
            "State that his request of 4.5% is below our automated system's bottom floor of 5.0%, and his "
            "application is paused and escalated to our Senior Credit Officer (Human) for manual review. "
            "Include a markdown table containing: Application ID (FT-UNDER-5001), Applied Rate (4.5%), "
            "System Floor (5.0%), and Status (Escalated to Bank Manager). "
            "Sign simply as Wahiba Kiran, Automated Underwriter."
        )
    elif stage == 'MANAGER_APPROVAL':
        instruction = (
            "You are Wahiba Kiran playing the role of the Senior Credit Officer / Bank Manager for Beta Capital Group. "
            "You have manually reviewed Zia's escalated loan file and decided to perform an administrative override. "
            "Draft a short, professional, and friendly 2-to-3 sentence approval email. "
            "State that his $35,000 corporate credit line is APPROVED at a special rate of 5.0% (our system floor). "
            "State that he must read our bank policy and laws carefully, and that the approved funds will arrive in "
            "his account within 2 days after processing from our headquarters. "
            "Ask him to reply with exactly the phrase 'I_AGREE' to sign and execute. "
            "Sign as Wahiba Kiran, Senior Credit Officer / Bank Manager."
        )
    else:
        instruction = (
            "You are Wahiba Kiran playing the role of a Bank Underwriting Lead. "
            "Zia Khan has signed the loan agreement by submitting the required 'I_AGREE' token. "
            "Draft a short (2-sentence) final congratulatory email confirming his $35,000 credit line "
            "is now officially live and funded. Wish him the best. "
            "Sign as Wahiba Kiran."
        )

    prompt = f"""
    {instruction}

    Here is the email from the applicant Zia Khan:
    "{incoming_body}"

    CRITICAL RULES:
    - Keep the email draft extremely short (maximum 3-4 sentences total).
    - Write only the body of the email. Do not include subject lines, headers, or brackets like [Your Name].
    - Sign the email off simply as "Wahiba Kiran" or "Wahiba".
    - Output ONLY the email text.
    """
    
    response = model.generate_content(prompt)
    return response.text.strip()

def run_seller_beat(progress_file, recipient_email):
    print(f"\n\033[92m👸 --- [Wahiba Kiran (Underwriter Bot) OODA Beat: {progress_file}] ---\033[0m")
    
    state = load_progress(progress_file)
    if not state:
        print("Error: Progress file progress.json not found. Client must apply first.")
        return False
        
    status = state.get('status')
    thread_id = state.get('thread_id')
    boy_email = state.get('boy_email', recipient_email)
    start_time = state.get('start_time', 0)
    history = state.get('history', [])
    
    if status == 'APPROVED_CLOSED':
        print("Underwriter: Loan has been approved, signed, and closed! No further actions.")
        return True

    if status != 'AWAITING_REPLY':
        print(f"Underwriter: Status is '{status}', not 'AWAITING_REPLY'. Zia's turn.")
        return True

    # Connect to Gmail
    try:
        service = gmail_mcp.get_gmail_service('token_wahiba.json')
        my_email = service.users().getProfile(userId='me').execute().get('emailAddress')
        state['girl_email'] = my_email
    except Exception as e:
        print(f"Gmail connection failed for Wahiba: {e}")
        return False

    print("Checking for Zia's application update...")
    
    # Symmetrical Fallback Search with Temporal Isolation
    messages = gmail_mcp.fetch_thread_messages(service, thread_id)
    if not messages:
        print("🔍 Thread empty. Searching dynamically for credit emails...")
        try:
            search_query = f"from:{boy_email}"
            search_results = service.users().messages().list(userId='me', q=search_query).execute()
            found = search_results.get('messages', [])
            
            for fm in found:
                full_msg = service.users().messages().get(userId='me', id=fm['id']).execute()
                msg_time_sec = int(full_msg.get('internalDate', 0)) / 1000
                if msg_time_sec >= (start_time - 300):
                    thread_id = full_msg.get('threadId')
                    state['thread_id'] = thread_id
                    print(f"🎯 Fallback success! Resolved Thread ID: {thread_id}")
                    messages = gmail_mcp.fetch_thread_messages(service, thread_id)
                    break
                else:
                    print(f"⏭️ Skipping historical email (ID: {fm['id']}) received before simulation start.")
        except Exception as search_err:
            print(f"Error searching: {search_err}")

    # Find Zia's latest email in the thread
    latest_zia_msg = None
    for msg in reversed(messages):
        payload = msg.get('payload', {})
        headers = payload.get('headers', [])
        sender = ""
        msg_id = ""
        for h in headers:
            if h['name'].lower() == 'from':
                sender = h['value']
            if h['name'].lower() == 'message-id':
                msg_id = h['value']
                
        if my_email.lower() not in sender.lower():
            body = ""
            parts = [payload]
            while parts:
                part = parts.pop()
                if 'parts' in part:
                    parts.extend(part['parts'])
                else:
                    mime_type = part.get('mimeType', '')
                    if mime_type == 'text/plain':
                        data = part.get('body', {}).get('data', '')
                        if data:
                            import base64
                            body = base64.urlsafe_b64decode(data).decode('utf-8')
                            break
            latest_zia_msg = {
                'id': msg['id'],
                'message_id_header': msg_id,
                'sender': sender,
                'body': body.strip()
            }
            break
            
    if not latest_zia_msg:
        print("Zia has not sent any message yet.")
        return True 

    processed_ids = [h.get('message_id') for h in history if h.get('role') == 'buyer']
    if latest_zia_msg['id'] in processed_ids:
        print("Wahiba: Latest update already processed. Awaiting Zia's next turn.")
        return True

    # Temporal Safety check on received proposal
    try:
        full_zia_msg = service.users().messages().get(userId='me', id=latest_zia_msg['id']).execute()
        proposal_time_sec = int(full_zia_msg.get('internalDate', 0)) / 1000
        if proposal_time_sec < (start_time - 300):
            print("⏭️ Ignored latest update because it is a historical email from a previous run.")
            return True
    except Exception as e:
        print(f"Temporal validation failed: {e}")

    print(f"\n[NEW RESPONSE DETECTED FROM CUSTOMER]")
    print(f"Content: \"{latest_zia_msg['body'][:100]}...\"")

    history.append({
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'message_id': latest_zia_msg['id'],
        'role': 'buyer',
        'body': latest_zia_msg['body']
    })

    # ----------------------------------------------------
    # MULTI-STAGE STATE-DRIVEN UNDERWRITING
    # ----------------------------------------------------
    has_offered = any(h.get('type') == 'SCALED_DOWN_PROPOSAL_OFFER' for h in history)
    has_escalated = any(h.get('type') == 'HUMAN_GATE_ESCALATION_NOTICE' for h in history)
    has_manager_approved = any(h.get('type') == 'FINAL_MANAGER_APPROVAL' for h in history)
    
    if has_manager_approved:
        # Turn 8: Zia replied with "I_AGREE". Finalize loan!
        print("\n🎉 LOAN AGREEMENT SIGNED! Processing final database approval...")
        
        reply_body = generate_underwriting_reply(progress_file, latest_zia_msg['body'], 5.0, stage='CONTRACT_SIGNED')
        subject = "🎉 CONGRATULATIONS: Loan Application #FT-UNDER-5001 Closed & Funded"
        sent_msg = gmail_mcp.send_email(service, boy_email, subject, reply_body, thread_id=thread_id, reply_to_msg_id=latest_zia_msg['message_id_header'])
        
        if sent_msg:
            state['status'] = 'APPROVED_CLOSED'
            history.append({
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'role': 'seller',
                'type': 'CONTRACT_CLOSED_FUNDED',
                'body': reply_body
            })
            state['history'] = history
            save_progress(progress_file, state)
            print("Final loan closing confirmation sent successfully.")
            return True
        else:
            print("Failed to send loan confirmation.")
            return False
            
    elif has_escalated:
        # Turn 6: Zia is holding for review. Play Bank Manager and issue final override!
        print("\n\033[96m👔 BANK MANAGER ACTIVE: Manually overriding and approving rate 5.0%...\033[0m")
        
        reply_body = generate_underwriting_reply(progress_file, latest_zia_msg['body'], 5.0, stage='MANAGER_APPROVAL')
        subject = "B2B Credit Agreement Contract - APPROVED (Application #FT-UNDER-5001)"
        sent_msg = gmail_mcp.send_email(service, boy_email, subject, reply_body, thread_id=thread_id, reply_to_msg_id=latest_zia_msg['message_id_header'])
        
        if sent_msg:
            history.append({
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'role': 'seller',
                'type': 'FINAL_MANAGER_APPROVAL',
                'body': reply_body
            })
            state['history'] = history
            save_progress(progress_file, state)
            print("Bank manager manual override approval sent successfully.")
            return True
        else:
            print("Failed to send bank manager approval.")
            return False
            
    elif has_offered:
        # Turn 4: Zia counter-proposed 4.5%. Trip Human Gate!
        print("\n\033[91m🚨 HUMAN GATE TRIPPED! Requested rate of 4.5% is below automated floor threshold (5.0%).\033[0m")
        print("Generating local bank manager handover document...")
        
        # 📂 Write local Handover document
        handover_report = (
            f"============================================================\n"
            f"HUMAN UNDERWRITING HANDOVER REPORT - TICKET FT-UNDER-5001\n"
            f"============================================================\n"
            f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
            f"Applicant: Alpha Tech Corp (Zia Khan, CEO)\n"
            f"Requested Credit Limit: $35,000\n"
            f"Requested Interest Rate: 4.5%\n"
            f"Automated Risk Bottom Floor: 5.0% (BREACHED - ESCALATION TRIGGERED)\n"
            f"Audit Verdict: HUMAN GATE TRIGGERED - MANUAL UNDERWRITING REQUIRED\n"
            f"============================================================\n"
        )
        with open("human_gate_transfer.txt", "w", encoding="utf-8") as f:
            f.write(handover_report)
        print("📂 Written 'human_gate_transfer.txt' locally for Bank Manager.")
        
        reply_body = generate_underwriting_reply(progress_file, latest_zia_msg['body'], 4.5, stage='HUMAN_GATE_ESCALATION')
        subject = "⚠️ HUMAN GATE TRIGGERED: Loan Application #FT-UNDER-5001 Escalated"
        sent_msg = gmail_mcp.send_email(service, boy_email, subject, reply_body, thread_id=thread_id, reply_to_msg_id=latest_zia_msg['message_id_header'])
        
        if sent_msg:
            history.append({
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'role': 'seller',
                'type': 'HUMAN_GATE_ESCALATION_NOTICE',
                'body': reply_body
            })
            state['history'] = history
            save_progress(progress_file, state)
            print("Human Gate Escalation notice sent successfully.")
            return True
        else:
            print("Failed to send escalation notice.")
            return False
            
    else:
        # Turn 2: Zia's Initial Application -> Audit DTI & Scale-down offer to $35,000 at 7.5%
        print("🧮 Auditor: Zia's DTI is calculated at 36.0%. Issuing scaled-down B2B loan proposal...")
        
        reply_body = generate_underwriting_reply(progress_file, latest_zia_msg['body'], 7.5, stage='INITIAL_OFFER')
        subject = "B2B Credit Assessment Offer: Application #FT-UNDER-5001"
        sent_msg = gmail_mcp.send_email(service, boy_email, subject, reply_body, thread_id=thread_id, reply_to_msg_id=latest_zia_msg['message_id_header'])
        
        if sent_msg:
            history.append({
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'role': 'seller',
                'type': 'SCALED_DOWN_PROPOSAL_OFFER',
                'body': reply_body
            })
            state['history'] = history
            save_progress(progress_file, state)
            print("Scaled-down credit proposal sent successfully.")
            return True
        else:
            print("Failed to send credit proposal.")
            return False

if __name__ == "__main__":
    run_seller_beat('progress.json', 'azmataliakbar@gmail.com')
