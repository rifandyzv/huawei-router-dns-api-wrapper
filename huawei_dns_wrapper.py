import requests
import base64
import re
from bs4 import BeautifulSoup
import json

class HuaweiDNSWrapper:
    def __init__(self, ip="192.168.18.1", username="Epuser", password="userEp"):
        self.base_url = f"http://{ip}"
        self.username = username
        self.password = password
        self.session = requests.Session()
        self.hw_token = None
        self.ont_token = None

    def _get_hw_token(self):
        """Fetch the hardware token required for login."""
        url = f"{self.base_url}/asp/GetRandCount.asp"
        # The router expects this initial cookie
        self.session.cookies.set("Cookie", "body:Language:english:id=-1", path="/")
        
        headers = {
            "Referer": f"{self.base_url}/",
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        response = self.session.post(url, headers=headers)
        if response.status_code == 200:
            token = response.text.encode('utf-8').decode('utf-8-sig').strip()
            print(f"Retrieved HW Token: {token}")
            return token
        return None

    def login(self):
        """Perform login and establish a session."""
        self.hw_token = self._get_hw_token()
        if not self.hw_token:
            print("Failed to get hardware token.")
            return False

        url = f"{self.base_url}/login.cgi"
        encoded_password = base64.b64encode(self.password.encode()).decode()
        
        payload = {
            "UserName": self.username,
            "PassWord": encoded_password,
            "Language": "english",
            "x.X_HW_Token": self.hw_token
        }
        
        headers = {
            "Referer": f"{self.base_url}/",
            "Content-Type": "application/x-www-form-urlencoded",
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        
        response = self.session.post(url, data=payload, headers=headers)
        
        print(f"Response Cookies: {self.session.cookies.get_dict()}")
        
        # After a successful login, the router usually sets a session cookie.
        if response.status_code == 200 and ("main.asp" in response.text or "redirect" in response.text.lower() or "top.location.replace" in response.text or "index.asp" in response.text):
            print("Login request sent. Verifying session...")
            if self.is_logged_in():
                print("Login verified.")
                return True
        
        print(f"Login failed. Status: {response.status_code}")
        print(f"Response snippet: {response.text[:500]}")
        return False

    def is_logged_in(self):
        """Check if the current session is valid."""
        url = f"{self.base_url}/html/bbsp/dnsconfiguration/dnshosts.asp"
        response = self.session.get(url)
        return response.status_code == 200 and "DnsHostsList" in response.text

    def _get_ont_token(self):
        """Navigate to DNS page to get the onttoken for CRUD operations."""
        url = f"{self.base_url}/html/bbsp/dnsconfiguration/dnshosts.asp"
        response = self.session.get(url)
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, 'html.parser')
            token_input = soup.find('input', {'name': 'onttoken'})
            if token_input:
                self.ont_token = token_input.get('value')
                print(f"Retrieved onttoken: {self.ont_token}")
                return self.ont_token
            else:
                print("onttoken input not found in page.")
        else:
            print(f"Failed to fetch DNS page for token. Status: {response.status_code}")
        return None

    def get_dns_records(self):
        """List all DNS entries from the correct backend source."""
        url = f"{self.base_url}/html/bbsp/common/dnshostslist.asp"
        response = self.session.get(url)
        if response.status_code == 200:
            # Format: new DnsHostsItemClass("Path","IP","Domain")
            # Example: new DnsHostsItemClass("InternetGatewayDevice.X_HW_DNS.HOSTS.1","192\x2e168\x2e18\x2e100","chat\x2eai\x2ehome")
            records = re.findall(r'new DnsHostsItemClass\("(.*?)","(.*?)","(.*?)"\)', response.text)
            dns_list = []
            for domain_path, ip_address, domain_name in records:
                # Clean up hex escapes like \x2e
                ip_address = ip_address.replace('\\x2e', '.')
                domain_name = domain_name.replace('\\x2e', '.')
                
                dns_list.append({
                    "domain_path": domain_path,
                    "domain_name": domain_name,
                    "ip_address": ip_address
                })
            return dns_list
        else:
            print(f"Failed to fetch dnshostslist.asp. Status: {response.status_code}")
        return []

    def add_dns_record(self, domain_name, ip_address):
        """Add a new DNS record."""
        token = self._get_ont_token()
        if not token:
            return False

        url = f"{self.base_url}/add.cgi?x=InternetGatewayDevice.X_HW_DNS.HOSTS&RequestFile=html/ipv6/not_find_file.asp"
        payload = {
            "x.IPAddress": ip_address,
            "x.DomainName": domain_name,
            "x.X_HW_Token": token
        }
        
        headers = {
            "Referer": f"{self.base_url}/html/bbsp/dnsconfiguration/dnshosts.asp"
        }
        
        response = self.session.post(url, data=payload, headers=headers)
        # 404 is treated as success because the router redirects to a non-existent file 
        # (not_find_file.asp) after a successful operation.
        return response.status_code in [200, 404]

    def update_dns_record(self, domain_path, domain_name, ip_address):
        """Update an existing DNS record."""
        token = self._get_ont_token()
        if not token:
            return False

        url = f"{self.base_url}/set.cgi?x={domain_path}&RequestFile=html/ipv6/not_find_file.asp"
        payload = {
            "x.IPAddress": ip_address,
            "x.DomainName": domain_name,
            "x.X_HW_Token": token
        }
        
        headers = {
            "Referer": f"{self.base_url}/html/bbsp/dnsconfiguration/dnshosts.asp"
        }
        
        response = self.session.post(url, data=payload, headers=headers)
        return response.status_code in [200, 404]

    def delete_dns_record(self, domain_path):
        """Delete a DNS record by its internal path."""
        token = self._get_ont_token()
        if not token:
            return False

        url = f"{self.base_url}/del.cgi?x=InternetGatewayDevice.X_HW_DNS.HOSTS&RequestFile=html/ipv6/not_find_file.asp"
        payload = {
            domain_path: "",
            "x.X_HW_Token": token
        }
        
        headers = {
            "Referer": f"{self.base_url}/html/bbsp/dnsconfiguration/dnshosts.asp"
        }
        
        response = self.session.post(url, data=payload, headers=headers)
        return response.status_code in [200, 404]

