import streamlit as st
from web3 import Web3
import json
import pandas as pd

st.set_page_config(page_title="Healthcare Data Exchange DApp", page_icon="🏥", layout="wide")

st.title("🏥 Decentralized Healthcare Data Exchange Platform")
st.markdown("Patient-controlled consent, record hash verification, and immutable audit logs on Ethereum.")
st.markdown("---")

# 1. Connect to Local Hardhat Node
GANACHE_URL = "http://127.0.0.1:8545"
w3 = Web3(Web3.HTTPProvider(GANACHE_URL))

if not w3.is_connected():
    st.error("⚠️ Could not connect to local Hardhat blockchain node. Make sure `npx hardhat node` is running!")
    st.stop()
else:
    st.sidebar.success("Connected to Local Blockchain ✅")

# Hardhat default accounts selector
accounts = w3.eth.accounts
selected_account = st.sidebar.selectbox("Select Active Wallet (Account)", accounts)
w3.eth.default_account = selected_account

st.sidebar.info(f"Active Address:\n`{selected_account}`")

# Contract Configuration (Update with your deployed contract address from Hardhat deployment)
st.sidebar.markdown("---")
CONTRACT_ADDRESS = st.sidebar.text_input("Deployed Contract Address", value="0x5FbDB2315678afecb367f032d93F642f64180aa3")

# Simplified ABI for the UI interaction
CONTRACT_ABI = [
    {
        "inputs": [{"internalType": "address", "name": "who", "type": "address"}, {"internalType": "enum HealthcareDataExchange.Role", "name": "role", "type": "uint8"}],
        "name": "registerParticipant",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function"
    },
    {
        "inputs": [
            {"internalType": "bytes32", "name": "recordId", "type": "bytes32"},
            {"internalType": "address", "name": "patient", "type": "address"},
            {"internalType": "string", "name": "recordType", "type": "string"},
            {"internalType": "bytes32", "name": "fileHash", "type": "bytes32"},
            {"internalType": "string", "name": "storageReference", "type": "string"}
        ],
        "name": "addMedicalRecord",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function"
    },
    {
        "inputs": [
            {"internalType": "bytes32", "name": "recordId", "type": "bytes32"},
            {"internalType": "address", "name": "doctor", "type": "address"},
            {"internalType": "string", "name": "purpose", "type": "string"},
            {"internalType": "uint256", "name": "durationInSeconds", "type": "uint256"}
        ],
        "name": "grantAccess",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function"
    }
]

try:
    contract = w3.eth.contract(address=Web3.to_checksum_address(CONTRACT_ADDRESS), abi=CONTRACT_ABI)
except Exception as e:
    st.warning("Please verify your deployed contract address in the sidebar.")

# Navigation Tabs
tab1, tab2, tab3 = st.tabs(["👤 Patient & Doctor Portal", "🏥 Hospital Record Registry", "📜 Audit & Compliance"])

with tab1:
    st.subheader("Patient Consent & Record Management")
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### Grant Doctor Access")
        rec_id_input = st.text_input("Record ID (bytes32 hex)", value="0x1234...")
        doctor_addr = st.text_input("Doctor Wallet Address", value=accounts[2] if len(accounts) > 2 else "")
        purpose = st.text_input("Access Purpose", value="Cardiology Treatment")
        duration = st.number_input("Duration (seconds)", value=3600)
        
        if st.button("Grant Access Permission"):
            try:
                tx_hash = contract.functions.grantAccess(
                    Web3.to_bytes(hexstr=rec_id_input),
                    Web3.to_checksum_address(doctor_addr),
                    purpose,
                    duration
                ).transact({'from': selected_account})
                st.success(f"Access granted successfully! Tx: {tx_hash.hex()}")
            except Exception as e:
                st.error(f"Transaction failed: {e}")

    with col2:
        st.markdown("### Role Registration (Admin Only)")
        target_user = st.text_input("User Wallet Address", value=selected_account)
        role_choice = st.selectbox("Assign Role", ["PATIENT", "DOCTOR", "HOSPITAL"])
        role_mapping = {"PATIENT": 1, "DOCTOR": 2, "HOSPITAL": 3}
        
        if st.button("Register Participant"):
            try:
                tx_hash = contract.functions.registerParticipant(
                    Web3.to_checksum_address(target_user),
                    role_mapping[role_choice]
                ).transact({'from': accounts[0]}) # Assumes account 0 is admin
                st.success(f"User registered as {role_choice}! Tx: {tx_hash.hex()}")
            except Exception as e:
                st.error(f"Registration failed: {e}")

with tab2:
    st.subheader("Hospital Record Metadata & Hash Registry")
    with st.form("add_record_form"):
        r_id = st.text_input("Unique Record ID (e.g. hash of REC-001)", value="0x89abcdef...")
        patient_p = st.text_input("Patient Wallet Address", value=accounts[1] if len(accounts) > 1 else "")
        rtype = st.selectbox("Record Type", ["Lab Report", "Prescription", "Imaging", "Discharge Summary"])
        f_hash = st.text_input("File SHA-256 Hash", value="0x334455...")
        ipfs_uri = st.text_input("Storage Reference (IPFS CID / URI)", value="ipfs://bafybeic...")
        
        submitted = st.form_submit_button("Register Record on Ledger")
        if submitted:
            try:
                tx_hash = contract.functions.addMedicalRecord(
                    Web3.to_bytes(hexstr=r_id),
                    Web3.to_checksum_address(patient_p),
                    rtype,
                    Web3.to_bytes(hexstr=f_hash),
                    ipfs_uri
                ).transact({'from': selected_account})
                st.success(f"Medical record metadata registered! Tx: {tx_hash.hex()}")
            except Exception as e:
                st.error(f"Failed to register record: {e}")

with tab3:
    st.subheader("Immutable Blockchain Audit Log")
    st.info("Showing recent contract activity and event listeners.")
    
    # Placeholder for event logs
    sample_logs = [
        {"Event": "UserRegistered", "Actor": accounts[0], "Details": "Patient role assigned"},
        {"Event": "MedicalRecordAdded", "Actor": accounts[3] if len(accounts)>3 else "Hospital", "Details": "Lab Report hash anchored"},
        {"Event": "AccessGranted", "Actor": accounts[1], "Details": "Doctor authorized for 1 hour"}
    ]
    st.dataframe(pd.DataFrame(sample_logs), use_container_width=True)