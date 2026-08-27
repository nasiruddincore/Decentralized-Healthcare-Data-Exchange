# 🏥 Decentralized Healthcare Data Exchange Platform

![Solidity](https://img.shields.io/badge/Solidity-%5E0.8.20-blue)
![Hardhat](https://img.shields.io/badge/Hardhat-Testing%20%26%20Deploy-yellow)
![License](https://img.shields.io/badge/License-MIT-green)

A blockchain-based healthcare data exchange prototype using Solidity smart contracts for patient-controlled consent, medical record hash verification, role-based access, and immutable audit trails.

---

## 📋 Table of Contents
- [🏥 Decentralized Healthcare Data Exchange Platform](#-decentralized-healthcare-data-exchange-platform)
  - [📋 Table of Contents](#-table-of-contents)
  - [📌 Overview \& Problem Statement](#-overview--problem-statement)
  - [🎯 System Objectives](#-system-objectives)
  - [🏭 Industry Relevance](#-industry-relevance)
  - [🔒 Privacy Design (On-Chain vs Off-Chain)](#-privacy-design-on-chain-vs-off-chain)
  - [👥 Actors \& Role-Based Access](#-actors--role-based-access)
  - [🚀 Installation \& How to Run](#-installation--how-to-run)
    - [1. Clone the Repository](#1-clone-the-repository)

---

## 📌 Overview & Problem Statement
Traditional healthcare records are siloed across different hospital databases, making secure exchange slow, opaque, and vulnerable to unauthorized access. Centralized systems give patients little control over who views their sensitive health history. 

This project solves this by using a blockchain-based smart contract to act as a **decentralized permission manager**. Patients have granular control to grant or revoke access to their medical records.

## 🎯 System Objectives
* **Patient-Controlled Access:** Patients cryptographically grant and revoke access to specific doctors.
* **Record Verification:** File hashes (SHA-256) are stored on-chain to detect any off-chain data tampering.
* **Immutable Audit Trail:** Every time a record is added, permitted, or accessed, an immutable blockchain event is logged.

## 🏭 Industry Relevance
This architecture maps directly to real-world Web3 health-tech implementations used in:
* Hospital networks requiring interoperability without exposing central databases.
* Telemedicine platforms needing verifiable patient consent.
* Clinical research cohorts requiring anonymous, permissioned data access.

## 🔒 Privacy Design (On-Chain vs Off-Chain)
**Medical data is highly sensitive and should NEVER be stored directly on a public blockchain.**
* **Off-Chain (Secure Storage):** The actual medical documents (e.g., PDFs, JSON diagnostics) are kept off-chain (simulated locally or via IPFS).
* **On-Chain (Blockchain):** Only the record's **SHA-256 Hash**, the **Storage Reference URI**, the **Patient Address**, and the **Consent Access Rules** are stored on the smart contract.

## 👥 Actors & Role-Based Access
| Role | Permissions & Capabilities |
| :--- | :--- |
| **Patient** | Owns records, grants time-bound access to doctors, revokes access. |
| **Doctor** | Requests access; can only view records if explicitly authorized by the patient. |
| **Hospital** | Uploads verified record metadata and generates the integrity hash. |
| **Admin** | Registers authorized participants to the network. |

## 🚀 Installation & How to Run

### 1. Clone the Repository
```bash
git clone [https://github.com/yourusername/Decentralized-Healthcare-Data-Exchange.git](https://github.com/yourusername/Decentralized-Healthcare-Data-Exchange.git)
cd Decentralized-Healthcare-Data-Exchange