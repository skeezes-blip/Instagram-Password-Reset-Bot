#!/usr/bin/env python3
import requests
import time
import re

def banner():
    print("╔" + "═" * 58 + "╗")
    print("║{:^58}║".format("{RESET} - Instagram Password Reset Tool"))
    print("║{:^58}║".format("Developer : @klaws"))
    print("║{:^58}║".format("Instagram  : @twilitghts"))
    print("╚" + "═" * 58 + "╝\n")

def extract_full_email(response_text):
    """
    Extracts the full email from the Instagram API response, if possible.
    If the full email is not present, tries to reconstruct it from the censored hint, if possible.
    """
    # Try to extract full email from contact_point
    match = re.search(r'"contact_point"\s*:\s*"([^"]+)"', response_text)
    if match:
        return match.group(1)

    # Try to extract censored email hint (e.g., i***@g*****.com)
    hint_match = re.search(r'([a-zA-Z0-9_.+-])\*+\@([a-zA-Z0-9_.+-])\*+\.[a-zA-Z]{2,}', response_text)
    if hint_match:
        return hint_match.group(0)

    # Try to extract any visible email pattern
    email_match = re.search(r'[\w\.-]+@[\w\.-]+\.[a-zA-Z]{2,}', response_text)
    if email_match:
        return email_match.group(0)

    return "Not visible"

def check_email_taken(email):
    """
    Use Instagram's API to check if the email is registered (taken) or not (uncreated).
    Returns 'Taken' or 'Uncreated/Available'.
    """
    headers = {
        'authority': 'www.instagram.com',
        'accept': '*/*',
        'content-type': 'application/x-www-form-urlencoded',
        'origin': 'https://www.instagram.com',
        'referer': 'https://www.instagram.com/accounts/password/reset/',
        'user-agent': 'Mozilla/5.0 (Linux; Android 10)',
        'x-asbd-id': '129477',
        'x-csrftoken': 'missing',
        'x-ig-app-id': '936619743392459',
        'x-requested-with': 'XMLHttpRequest',
    }
    data = {'email_or_username': email, 'jazoest': '22210'}
    try:
        res = requests.post(
            "https://www.instagram.com/api/v1/web/accounts/account_recovery_send_ajax/",
            headers=headers,
            data=data
        ).text
        if "No users found" in res:
            return "Uncreated/Available"
        else:
            return "Taken"
    except Exception:
        return "Unknown"

def print_attempts_box(attempts, total_success):
    box_width = 56
    horizontal = "═"
    vertical = "║"
    tl, tr, bl, br = "╔", "╗", "╚", "╝"
    sep = "╟" + ("─" * (box_width - 2)) + "╢"
    header = f"{tl}{horizontal * (box_width - 2)}{tr}"
    footer = f"{bl}{horizontal * (box_width - 2)}{br}"
    
    print(header)
    print(f"{vertical}{'Instagram Password Reset Summary':^{box_width-2}}{vertical}")
    print(sep)
    for no, usr, stat, email, taken in attempts:
        print(f"{vertical} Attempt    : {no:<38}{vertical}")
        print(f"{vertical} Username   : {usr:<38}{vertical}")
        print(f"{vertical} Status     : {stat:<38}{vertical}")
        print(f"{vertical} Reset sent : {email:<38}{vertical}")
        print(f"{vertical} Email status: {taken:<37}{vertical}")
        print(sep)
    print(f"{vertical} Total Success: {total_success}{'/3' if len(attempts)==3 else ''}{'':<36}{vertical}")
    print(footer)

def main():
    banner()
    print("Enter Instagram usernames separated by commas (or one per line, end with empty line):")
    users = []
    line = input().strip()
    if ',' in line:
        users = [u.strip().lstrip("@") for u in line.split(",") if u.strip()]
    else:
        while line:
            users.append(line.strip().lstrip("@"))
            line = input().strip()
    if not users:
        print("No usernames entered.")
        return

    total_success = 0
    all_attempts = []
    for user in users:
        count = 0
        attempts = []
        blocked = False
        for num in range(1, 4):
            print(f"→ Sending attempt: [{num}] for [{user}]   ", end="\r")
            headers = {
                'authority': 'www.instagram.com',
                'accept': '*/*',
                'content-type': 'application/x-www-form-urlencoded',
                'origin': 'https://www.instagram.com',
                'referer': 'https://www.instagram.com/accounts/password/reset/',
                'user-agent': 'Mozilla/5.0 (Linux; Android 10)',
                'x-asbd-id': '129477',
                'x-csrftoken': 'missing',
                'x-ig-app-id': '936619743392459',
                'x-requested-with': 'XMLHttpRequest',
            }
            data = {'email_or_username': user, 'jazoest': '22210'}
            try:
                res = requests.post(
                    "https://www.instagram.com/api/v1/web/accounts/account_recovery_send_ajax/",
                    headers=headers, 
                    data=data
                ).text

                if any(block in res for block in ["Please wait", "Try again later", "temporarily blocked", "few minutes later"]):
                    status = "Blocked"
                    sent_to = "Rate Limited"
                    blocked = True

                elif "No users found" in res:
                    status = "User Not Found"
                    sent_to = "N/A"

                elif '"status":"ok"' in res:
                    sent_to = extract_full_email(res)
                    status = "Success"
                    count += 1

                else:
                    sent_to = "Not visible"
                    status = "Failed"

            except Exception as e:
                sent_to = "Not visible"
                status = f"Error: {e}"

            # Check if email is taken or uncreated (only if we have a visible email)
            if sent_to not in ["Not visible", "N/A", "Rate Limited"]:
                taken_status = check_email_taken(sent_to)
            else:
                taken_status = "Unknown"

            attempts.append((num, user, status, sent_to, taken_status))
            all_attempts.append((num, user, status, sent_to, taken_status))

            if blocked:
                break
            time.sleep(0.6)
        total_success += count

    print('\n')
    print_attempts_box(all_attempts, total_success)

    # Check for block
    if any(attempt[2] == "Blocked" for attempt in all_attempts):
        print("\n⚠️  Hold on! Instagram temporarily blocked reset attempts. Try again later.\n")

if __name__ == "__main__":
    main()