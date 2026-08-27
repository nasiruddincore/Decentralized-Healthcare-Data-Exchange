// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract HealthcareDataExchange {
    enum Role { NONE, PATIENT, DOCTOR, HOSPITAL }
    enum ConsentStatus { NONE, GRANTED, REVOKED }

    struct Participant {
        Role role;
        bool active;
    }

    struct MedicalRecord {
        bytes32 recordId;
        address patient;
        address createdBy;
        string recordType;
        bytes32 fileHash;
        string storageReference; // Off-chain reference (e.g., IPFS CID)
        uint256 timestamp;
        bool exists;
    }

    struct Consent {
        address grantee; // Doctor wallet address
        bytes32 recordId;
        string purpose;
        uint256 expiresAt;
        ConsentStatus status;
    }

    address public admin;
    
    mapping(address => Participant) public participants;
    mapping(bytes32 => MedicalRecord) public records;
    mapping(bytes32 => Consent[]) public consents;

    // Audit Trail Events
    event UserRegistered(address indexed who, Role role);
    event MedicalRecordAdded(bytes32 indexed recordId, address indexed patient, address indexed createdBy, string recordType);
    event AccessGranted(bytes32 indexed recordId, address indexed patient, address indexed doctor, uint256 expiresAt);
    event AccessRevoked(bytes32 indexed recordId, address indexed patient, address indexed doctor);
    event RecordAccessed(bytes32 indexed recordId, address indexed doctor);

    modifier onlyAdmin() {
        require(msg.sender == admin, "Not authorized: Admin only");
        _;
    }

    modifier onlyActive(address account) {
        require(participants[account].active, "Participant is not active");
        _;
    }

    constructor() {
        admin = msg.sender;
    }

    function registerParticipant(address who, Role role) external onlyAdmin {
        require(role != Role.NONE, "Invalid role");
        participants[who] = Participant(role, true);
        emit UserRegistered(who, role);
    }

    function addMedicalRecord(
        bytes32 recordId,
        address patient,
        string calldata recordType,
        bytes32 fileHash,
        string calldata storageReference
    ) external onlyActive(msg.sender) {
        require(participants[patient].role == Role.PATIENT, "Target address is not a registered patient");
        require(!records[recordId].exists, "Record ID already exists");

        records[recordId] = MedicalRecord({
            recordId: recordId,
            patient: patient,
            createdBy: msg.sender,
            recordType: recordType,
            fileHash: fileHash,
            storageReference: storageReference,
            timestamp: block.timestamp,
            exists: true
        });

        emit MedicalRecordAdded(recordId, patient, msg.sender, recordType);
    }

    function grantAccess(
        bytes32 recordId,
        address doctor,
        string calldata purpose,
        uint256 durationInSeconds
    ) external onlyActive(msg.sender) {
        MedicalRecord memory rec = records[recordId];
        require(rec.exists, "Record does not exist");
        require(rec.patient == msg.sender, "Only the patient can grant access");
        require(participants[doctor].role == Role.DOCTOR, "Grantee must be a registered doctor");

        uint256 expiresAt = block.timestamp + durationInSeconds;
        consents[recordId].push(Consent({
            grantee: doctor,
            recordId: recordId,
            purpose: purpose,
            expiresAt: expiresAt,
            status: ConsentStatus.GRANTED
        }));

        emit AccessGranted(recordId, msg.sender, doctor, expiresAt);
    }

    function revokeAccess(bytes32 recordId, uint256 consentIndex) external onlyActive(msg.sender) {
        MedicalRecord memory rec = records[recordId];
        require(rec.exists, "Record does not exist");
        require(rec.patient == msg.sender, "Only the patient can revoke access");
        require(consentIndex < consents[recordId].length, "Invalid consent index");

        consents[recordId][consentIndex].status = ConsentStatus.REVOKED;
        emit AccessRevoked(recordId, msg.sender, consents[recordId][consentIndex].grantee);
    }

    function getRecord(bytes32 recordId) external onlyActive(msg.sender) returns (MedicalRecord memory) {
        MedicalRecord memory rec = records[recordId];
        require(rec.exists, "Record does not exist");

        if (msg.sender != rec.patient && msg.sender != rec.createdBy) {
            bool authorized = false;
            Consent[] memory recordConsents = consents[recordId];
            
            for (uint256 i = 0; i < recordConsents.length; i++) {
                if (recordConsents[i].grantee == msg.sender &&
                    recordConsents[i].status == ConsentStatus.GRANTED &&
                    block.timestamp <= recordConsents[i].expiresAt) {
                    authorized = true;
                    break;
                }
            }
            require(authorized, "Access denied: No active consent found");
        }

        emit RecordAccessed(recordId, msg.sender);
        return rec;
    }
}