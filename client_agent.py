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

def run_buyer_beat(progress_file, recipient_email):
    print(f"\n\033[94m👦 --- [Zia Khan (Applicant) OODA Beat: {progress_file}] ---\033[0m")
    
    state = load_progress(progress_file)
    if not state:
        state = {
            "status": "INITIATED",
            "application_id": "FT-UNDER-5001",
            "requested_amount": 50000,
            "approved_amount": 35000,
            "offered_rate": 7.5,
            "requested_rate": 4.5,
            "dti_ratio": 36.0,
            "boy_email": None,
            "girl_email": recipient_email,
            "thread_id": None,
            "start_time": time.time(),
            "history": []
        }
        
    status = state.get('status', 'INITIATED')
    girl_email = state.get('girl_email', recipient_email)
    thread_id = state.get('thread_id')
    start_time = state.get('start_time', 0)
    history = state.get('history', [])
    
    print(f"Applicant State Status: {status}")
    
    if status == 'APPROVED_CLOSED':
        print("Applicant: Loan has been approved, signed, and closed! No further actions.")
        return True

    # Connect to Gmail
    try:
        service = gmail_mcp.get_gmail_service('token_zia.json')
        my_email = service.users().getProfile(userId='me').execute().get('emailAddress')
        state['boy_email'] = my_email
    except Exception as e:
        print(f"Gmail connection failed for Zia: {e}")
        return False

    # 1. INITIATED -> Send Credit Request
    if status == 'INITIATED':
        print("Drafting corporate credit line application #FT-UNDER-5001...")
        
        draft_body = (
            f"Dear Underwriting Team,\n\n"
            f"Please find our corporate credit line application for Alpha Tech Corp (ID: FT-UNDER-5001).\n\n"
            f"We request a $50,000 credit limit. Our annual corporate revenue is $150,000 and "
            f"our existing monthly debt obligation is $4,500.\n\n"
            f"We look forward to your risk assessment.\n\n"
            f"Sincerely,\n"
            f"Zia Khan\n"
            f"CEO, Alpha Tech Corp"
        )
        
        print("✉️ Emailing Credit Application to Wahiba Kiran...")
        subject = 'B2B Corporate Credit Line Application - Alpha Tech Corp (#FT-UNDER-5001)'
        sent_msg = gmail_mcp.send_email(service, girl_email, subject, draft_body)
        
        if sent_msg:
            state['thread_id'] = sent_msg['threadId']
            state['status'] = 'AWAITING_REPLY'
            state['start_time'] = time.time()
            
            history.append({
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'message_id': sent_msg['id'],
                'role': 'buyer',
                'type': 'CREDIT_APPLICATION_SUBMITTED',
                'body': draft_body
            })
            state['history'] = history
            save_progress(progress_file, state)
            print("Credit Application Sent. State updated to AWAITING_REPLY.")
            return True
        else:
            print("Failed to send credit request.")
            return False

    # 2. AWAITING_REPLY -> Check & Negotiate Rate, Wait for Review, or Sign Final Approval
    elif status == 'AWAITING_REPLY':
        print("Checking for Underwriting Bot's response...")
        
        messages = gmail_mcp.fetch_thread_messages(service, thread_id)
        if not messages:
            print("🔍 Thread empty. Searching dynamically for replies...")
            try:
                search_query = f"from:{girl_email}"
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
                
        reply = gmail_mcp.get_latest_reply(service, thread_id, my_email)
        if not reply:
            print("No new replies found on the thread yet. Zia remains in current state.")
            return True # Handled, waiting
            
        processed_ids = [h.get('message_id') for h in history if h.get('role') == 'seller']
        if reply['id'] in processed_ids:
            print("Zia: Latest reply already processed. Awaiting new turns.")
            return True
            
        try:
            full_reply_msg = service.users().messages().get(userId='me', id=reply['id']).execute()
            reply_time_sec = int(full_reply_msg.get('internalDate', 0)) / 1000
            if reply_time_sec < (start_time - 300):
                print("⏭️ Ignored latest reply because it is a historical email from a previous run.")
                return True
        except Exception as e:
            print(f"Temporal validation failed: {e}")
            
        print(f"\n[NEW RESPONSE DETECTED FROM UNDERWRITING BOT]")
        print(f"Content: \"{reply['body'][:100]}...\"")
        
        # Record incoming message
        history.append({
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'message_id': reply['id'],
            'role': 'seller',
            'body': reply['body']
        })
        
        # ----------------------------------------------------
        # MULTI-STAGE CLIENT ROUTING
        # ----------------------------------------------------
        has_escalated = any(h.get('type') == 'HUMAN_GATE_ESCALATION_NOTICE' for h in history)
        has_final_approval = any(h.get('type') == 'FINAL_MANAGER_APPROVAL' for h in history)
        
        if has_final_approval:
            # Stage 3: We received the Bank Manager's final approval ($35k @ 5.0%) under banking laws!
            # Zia accepts the terms and signs the agreement with "I_AGREE"!
            print("✍️ Signing Contract: Zia agrees to terms and signs with token 'I_AGREE'...")
            
            signature_body = (
                f"Dear Underwriting Team,\\n\\n"
                f"Thank you and your Senior Credit Officer for the manual review and final loan approval! "
                f"We accept the corporate credit line of $35,000 at the approved rate of 5.0%.\\n\\n"
                f"We fully agree to be bound by all banking laws and our bank's repayment policies. "
                f"We look forward to the funds arriving in our account within 2 days as stated.\\n\\n"
                f"I_AGREE.\\n\\n"
                f"Best regards,\\n"
                f"Zia Khan\\n"
                f"CEO, Alpha Tech Corp"
            )
            gmail_mcp.send_email(service, girl_email, f"Re: {reply['subject']}", signature_body, thread_id=thread_id, reply_to_msg_id=reply['message_id_header'])
            state['status'] = 'APPROVED_CLOSED'
            
            history.append({
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'role': 'buyer',
                'type': 'CONTRACT_SIGNED_I_AGREE',
                'body': signature_body
            })
            
        elif has_escalated:
            # Stage 2: We received the Escalation Notice. Zia replies holding/waiting.
            print("⏳ Acknowledging Escalation: Zia confirms holding for manager review...")
            
            holding_body = (
                f"Dear Underwriting Team,\\n\\n"
                f"Thank you for the update. We fully understand that our 4.5% interest rate request "
                f"requires a manual review by your Senior Credit Officer.\\n\\n"
                f"We are standing by and will await the bank manager's manual contact directly.\\n\\n"
                f"Sincerely,\\n"
                f"Zia Khan\\n"
                f"CEO, Alpha Tech Corp"
            )
            gmail_mcp.send_email(service, girl_email, f"Re: {reply['subject']}", holding_body, thread_id=thread_id, reply_to_msg_id=reply['message_id_header'])
            
            history.append({
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'role': 'buyer',
                'type': 'HOLDING_FOR_REVIEW',
                'body': holding_body
            })
            
        else:
            # Stage 1: We received the scaled-down $35,000 at 7.5% interest. We counter-propose 4.5%!
            print("🔧 Negotiation: Zia accepts the $35,000 limit but demands 4.5% interest...")
            
            negotiation_body = (
                f"Dear Underwriting Team,\\n\\n"
                f"Thank you for the update. We accept the scaled-down $35,000 credit limit.\\n\\n"
                f"However, we request a lower interest rate of 4.5% based on our excellent historical "
                f"business repayment records.\\n\\n"
                f"Please let us know if we can finalize this agreement.\\n\\n"
                f"Sincerely,\n"
                f"Zia Khan\n"
                f"CEO, Alpha Tech Corp"
            )
            gmail_mcp.send_email(service, girl_email, f"Re: {reply['subject']}", negotiation_body, thread_id=thread_id, reply_to_msg_id=reply['message_id_header'])
            
            history.append({
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'role': 'buyer',
                'type': 'RATE_COUNTER_PROPOSAL',
                'body': negotiation_body
            })
            
        state['last_beat'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        state['history'] = history
        save_progress(progress_file, state)
        print(f"Zia Beat Complete. New State Status: {state['status']}.")
        return True

if __name__ == "__main__":
    run_buyer_beat('progress.json', 'wahibakiran123@gmail.com')
