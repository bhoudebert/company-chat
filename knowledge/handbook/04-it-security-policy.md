# IT and Information Security Policy

**Version 5.1 — effective 15 February 2026. Owner: IT & Security.**

*Northwind Robotics is a fictional company. This document is sample content for the Company Chat demo.*

## Accounts and passwords

- Every employee has one personal account; sharing accounts is forbidden.
- Passwords are at least **14 characters**, unique to Northwind, and stored in the company password manager (Vaultwarden, vault.northwind.example).
- **Multi-factor authentication (MFA)** is mandatory on every company service. Use the authenticator app or a hardware key; SMS codes are not accepted.

## Remote access (VPN)

Access to internal services from outside the office requires the VPN, **NW Connect** (based on WireGuard).

1. Install NW Connect from the Self-Service portal (selfservice.northwind.example) on your company laptop.
2. Sign in with your company account and approve the MFA prompt.
3. Choose the gateway closest to you: Lyon, Rotterdam or Montreal.

If the VPN does not connect, restart NW Connect, check that your laptop clock is correct, then contact the IT Service Desk (ext. 4357). The VPN must not be used on personal devices.

## Devices

- Only company-managed laptops may access source code, customer data or robot firmware.
- Disks are encrypted; screens lock automatically after **5 minutes** of inactivity.
- Lost or stolen devices must be reported to security@northwind.example **within 1 hour**.

## Data classification

| Level | Examples | Rule |
| --- | --- | --- |
| Public | Website, brochures | No restriction |
| Internal | This handbook, org chart | Employees only |
| Confidential | Customer contracts, salaries, roadmap | Need-to-know, encrypted in transit |
| Restricted | Robot firmware signing keys, medical customer data | Named people only, logged access |

## Use of AI assistants

Use only the company assistant (Company Chat) and approved tools for work data. Never paste **Confidential** or **Restricted** data into public AI services. The company assistant is for professional use; requests unrelated to work are refused to save resources.

## Reporting incidents

Phishing emails are reported with the "Report phishing" button. Any suspected security incident (malware, data leak, unknown device on the network) is reported immediately to security@northwind.example or the 24/7 line +33 4 00 00 00 99. Reporting early is never blamed.
