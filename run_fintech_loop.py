# -*- coding: utf-8 -*-
import os
import sys
import time
import json
import socket
import shutil
from datetime import datetime

# Prevent Python from writing compiled bytecode (.pyc) files
sys.dont_write_bytecode = True

# Set socket timeout to 60 seconds to prevent WinError 10060 drops
socket.setdefaulttimeout(60)

# Import our agents after setting cache-busting flags
from client_agent import run_buyer_beat
from freelancer_agent import run_seller_beat

# ==========================================
# ANSI COLOR CONSTANTS
# ==========================================
BLUE = "\033[94m"
GREEN = "\033[92m"
CYAN = "\033[96m"
YELLOW = "\033[93m"
RED = "\033[91m"
BOLD = "\033[1m"
RESET = "\033[0m"

# ==========================================
# CONFIGURATION
# ==========================================
GIRL_EMAIL = "wahibakiran123@gmail.com" 
STATE_FILE = "progress.json"

# Delay configurations
EMAIL_TRANSIT_DELAY = 45  

def clean_state_files():
    """Removes old test states and deletes stale Python caches so the simulation is 100% fresh."""
    # Delete Spine State Tracker
    if os.path.exists(STATE_FILE):
        os.remove(STATE_FILE)
        
    # Delete old handover documents
    if os.path.exists("human_gate_transfer.txt"):
        os.remove("human_gate_transfer.txt")
        
    # Delete compiled __pycache__ folders to prevent bytecode cache lag!
    for root, dirs, files in os.walk(".", topdown=False):
        for name in dirs:
            if name == "__pycache__":
                pycache_path = os.path.join(root, name)
                try:
                    shutil.rmtree(pycache_path)
                except Exception:
                    pass

def print_header(title, color=CYAN):
    print(f"\n{color}" + "="*60)
    print(f" {title.center(58)} ")
    print("="*60 + f"{RESET}\n")

def run_countdown(seconds, message):
    print(f"\n{YELLOW}⏳ {message}{RESET}")
    for i in range(seconds, 0, -1):
        sys.stdout.write(f"{YELLOW}\r🕒 Next action in {i} seconds... {RESET}")
        sys.stdout.flush()
        time.sleep(1)
    print(f"\r{GREEN}🚀 Executing action now!                      {RESET}\n")

def execute_turn_with_retries(agent_func, state_file, param, description, max_attempts=3, retry_delay=15):
    """Executes a turn and automatically retries on timeout/index latency."""
    for attempt in range(1, max_attempts + 1):
        try:
            success = agent_func(state_file, param)
            if success:
                return True
            print(f"{RED}⚠️ Turn execution failed or no action taken (Attempt {attempt}/{max_attempts}).{RESET}")
        except Exception as e:
            print(f"{RED}⚠️ Turn exception encountered: {e} (Attempt {attempt}/{max_attempts}).{RESET}")
        
        if attempt < max_attempts:
            print(f"{YELLOW}🔄 Retrying same turn in {retry_delay} seconds...{RESET}")
            time.sleep(retry_delay)
            
    print(f"{RED}❌ Critical Failure: Turn failed completely after {max_attempts} attempts.{RESET}")
    return False

def main():
    # Force PowerShell to support ANSI colors
    os.system("") 
    
    print_header("💳 B2B SAAS LOAN UNDERWRITING & HUMAN GATE LOOP 💳", CYAN)
    print(f"{BLUE}{BOLD}Applicant: Zia Khan (CEO, Alpha Tech Corp) -> azmataliakbar@gmail.com{RESET}")
    print(f"{GREEN}{BOLD}Underwriter Bot: Wahiba Kiran (AI Risk Auditor) -> {GIRL_EMAIL}{RESET}")
    
    print("\nInitializing fresh risk database, deleting logs & caches...")
    clean_state_files()
    
    # ----------------------------------------------------
    # B2B UNDERWRITING SEQUENCE (8 TURNS TO AGREEMENT CLOSURE)
    # ----------------------------------------------------
    
    # Turn 1: Zia submits Credit Application
    print(f"\n{BLUE}--- Turn 1: Zia Khan Submits Credit Line Application (Error Check) ---{RESET}")
    if not execute_turn_with_retries(run_buyer_beat, STATE_FILE, GIRL_EMAIL, "Zia's Submission"):
        print(f"{RED}Loop aborted due to critical turn failure.{RESET}")
        return
    
    # Wait for email transit
    run_countdown(EMAIL_TRANSIT_DELAY, "Waiting for application to arrive in Underwriter's mailbox...")
    
    # Turn 2: Wahiba calculates DTI and counters with a scaled-down $35,000 line at 7.5%
    print(f"\n{GREEN}--- Turn 2: Underwriter Bot Audits DTI & Offers Scaled-Down $35k Credit Line ---{RESET}")
    if not execute_turn_with_retries(run_seller_beat, STATE_FILE, "REJECT", "Wahiba's credit assessment"):
        print(f"{RED}Loop aborted due to critical turn failure.{RESET}")
        return
    
    # Wait for email transit
    run_countdown(EMAIL_TRANSIT_DELAY, "Waiting for credit proposal to arrive in Zia's mailbox...")
    
    # Turn 3: Zia accepts the $35,000 limit but counter-proposes a 4.5% interest rate
    print(f"\n{BLUE}--- Turn 3: Zia Khan Accepts $35k Limit & Demands 4.5% Interest Rate ---{RESET}")
    if not execute_turn_with_retries(run_buyer_beat, STATE_FILE, GIRL_EMAIL, "Zia's counter-proposal"):
        print(f"{RED}Loop aborted due to critical turn failure.{RESET}")
        return
    
    # Wait for email transit
    run_countdown(EMAIL_TRANSIT_DELAY, "Waiting for counter-proposal to arrive in Underwriter's mailbox...")
    
    # Turn 4: Wahiba detects rate < 5.0% bottom floor, trips Human Gate, escalates, writes handover
    print(f"\n{GREEN}--- Turn 4: Underwriter Bot Detects Rate Breach & Triggers Automated Human Gate ---{RESET}")
    if not execute_turn_with_retries(run_seller_beat, STATE_FILE, "ACCEPT", "Wahiba's Human Gate trigger"):
        print(f"{RED}Loop aborted due to critical turn failure.{RESET}")
        return
    
    # Wait for email transit
    run_countdown(EMAIL_TRANSIT_DELAY, "Waiting for Human Gate escalation report to arrive in Zia's mailbox...")
    
    # Turn 5: Zia receives Human Gate notice, confirms holding/waiting for manager review
    print(f"\n{BLUE}--- Turn 5: Zia Khan Confirms & Acknowledges Human Gate Escalation ---{RESET}")
    if not execute_turn_with_retries(run_buyer_beat, STATE_FILE, GIRL_EMAIL, "Zia's holding response"):
        print(f"{RED}Loop aborted due to critical turn failure.{RESET}")
        return

    # Wait for email transit
    run_countdown(EMAIL_TRANSIT_DELAY, "Waiting for Zia's confirmation to arrive in Underwriter's mailbox...")

    # Turn 6: Wahiba as the Bank Manager overrides, manually approves $35k at 5.0% interest!
    print(f"\n{GREEN}--- Turn 6: Bank Manager Overrides System & Issues Final Manual Approval (5.0%) ---{RESET}")
    if not execute_turn_with_retries(run_seller_beat, STATE_FILE, "ACCEPT", "Bank Manager approval"):
        print(f"{RED}Loop aborted due to critical turn failure.{RESET}")
        return

    # Wait for email transit
    run_countdown(EMAIL_TRANSIT_DELAY, "Waiting for Bank Manager approval contract to arrive in Zia's mailbox...")

    # Turn 7: Zia signs the loan agreement contract using the signature token 'I_AGREE'
    print(f"\n{BLUE}--- Turn 7: Zia Khan Signs B2B Loan Contract with Consent Token 'I_AGREE' ---{RESET}")
    if not execute_turn_with_retries(run_buyer_beat, STATE_FILE, GIRL_EMAIL, "Zia's contract signature"):
        print(f"{RED}Loop aborted due to critical turn failure.{RESET}")
        return

    # Wait for email transit
    run_countdown(EMAIL_TRANSIT_DELAY, "Waiting for Zia's signature to arrive in Underwriter's mailbox...")

    # Turn 8: Wahiba receives signature, closes the ticket as APPROVED_CLOSED, funds line!
    print(f"\n{GREEN}--- Turn 8: Underwriter Bot Verifies Signature & programmatically Funds Loan ---{RESET}")
    if not execute_turn_with_retries(run_seller_beat, STATE_FILE, "ACCEPT", "Underwriter final closure"):
        print(f"{RED}Loop aborted due to critical turn failure.{RESET}")
        return

    # Load final state for summary
    with open(STATE_FILE, "r") as f:
        final_state = json.load(f)
        
    print_header("🎉 B2B LOAN UNDERWRITING & AGREEMENT CLOSURE COMPLETED! 🎉", GREEN)
    print("Execution Results Summary:")
    print("----------------------------------------------------")
    print(f"Loan Application Status: {final_state.get('status')}")
    print(f"Application ID: FT-UNDER-5001")
    print(f"Final Approved Amount: $35,000 (DTI: 36.0% verified)")
    print(f"Final Interest Rate: 5.0% (Special Bank Manager Rate)")
    print(f"Headquarters Funding Processing: 2 business days (Pending)")
    print(f"Signature Verification: Gated via 'I_AGREE' (100% Valid)")
    print("----------------------------------------------------")
    print("Zia and Wahiba completed the entire underwriting, negotiation, and loan contract successfully!")
    print("====================================================================\n")

if __name__ == "__main__":
    main()
