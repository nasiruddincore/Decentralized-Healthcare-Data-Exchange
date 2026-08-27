const { expect } = require("chai");
const { ethers } = require("hardhat");

describe("HealthcareDataExchange", function () {
  it("Should register users, add record, grant consent, and enforce revocation", async function () {
    const [admin, patient, doctor] = await ethers.getSigners();
    
    const Factory = await ethers.getContractFactory("HealthcareDataExchange");
    const exchange = await Factory.deploy();
    await exchange.waitForDeployment();

    // 1. Register Roles (1 = PATIENT, 2 = DOCTOR)
    await exchange.registerParticipant(patient.address, 1);
    await exchange.registerParticipant(doctor.address, 2);

    // 2. Add Medical Record Hash & Metadata
    const recordId = ethers.keccak256(ethers.toUtf8Bytes("REC-001"));
    const fileHash = ethers.keccak256(ethers.toUtf8Bytes("dummy_file_content"));
    
    await exchange.connect(patient).addMedicalRecord(
      recordId, 
      patient.address, 
      "Lab Report", 
      fileHash, 
      "ipfs://bafybeic..."
    );

    // 3. Doctor attempts access before consent -> Should fail
    await expect(
      exchange.connect(doctor).getRecord(recordId)
    ).to.be.revertedWith("Access denied: No active consent found");

    // 4. Patient grants access to doctor
    await exchange.connect(patient).grantAccess(recordId, doctor.address, "Treatment", 3600);

    // 5. Doctor accesses record successfully after consent
    const record = await exchange.connect(doctor).getRecord(recordId);
    expect(record.recordType).to.equal("Lab Report");

    // 6. Patient revokes access
    await exchange.connect(patient).revokeConsent(recordId, 0);

    // 7. Doctor access should now revert after revocation
    await expect(
      exchange.connect(doctor).getRecord(recordId)
    ).to.be.revertedWith("Access denied: No active consent found");
  });
});
