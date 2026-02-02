# Huawei EG8041V5 DNS API Wrapper

A Python-based API wrapper and FastAPI REST service for managing DNS host configurations on Huawei EG8041V5 routers. This tool is specifically tested and confirmed to work with Indihome, Biznet Home or other compatible Huawei routers.

## 🌟 Features

- **Automated Authentication**: Handles hardware token retrieval and Base64 password encoding.
- **RESTful API**: Clean FastAPI interface for CRUD operations.
- **Intuitive Selectors**: Manage DNS records using `domain_name` instead of complex internal router paths.
- **Session Management**: Maintains persistent connections and handles the router's unique cookie requirements.

## 🛠️ Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/rifandyzv/huawei-router-dns-api-wrapper.git
   ```

2. **Set up environment variables**:
   Create a `.env` file with your router credentials (required by `huawei_dns_wrapper.py`):
   ```env
   ROUTER_IP=192.168.1.1
   ROUTER_USER=telecomadmin
   ROUTER_PASS=admintelecom
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## 🚀 Usage

### Running the REST API

Start the FastAPI server:
```bash
uvicorn api:app --reload --port 8000
```

Access the interactive documentation at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) to test the endpoints.

### Using the Python Wrapper Directly

```python
from huawei_dns import HuaweiDNSWrapper

router = HuaweiDNSWrapper(ip="192.168.1.1", username="Epuser", password="userEp")

if router.login():
    # Add a DNS record
    router.add_dns_record("my.local", "192.168.1.100")
    
    # List all records
    records = router.get_dns_records()
    print(records)
```

## 📡 API Endpoints

- **GET `/dns`**: Fetch all static DNS entries.
- **POST `/dns`**: Add a new entry (`domain_name`, `ip_address`).
- **PUT `/dns/{domain_name}`**: Update an existing entry by name.
- **DELETE `/dns/{domain_name}`**: Delete an entry by name.

## 📌 Compatibility

This wrapper is designed for the Huawei EG8041V5 ONT and has been verified on:
- **Indihome** (Default IP often `192.168.1.1` or `192.168.18.1`)
- **Biznet Home** (Default IP often `192.168.1.1`)

## ⚠️ Disclaimer

This is a community-driven project and is not affiliated with Huawei or any ISP. Use it responsibly and ensure you do not violate your ISP's terms of service.

