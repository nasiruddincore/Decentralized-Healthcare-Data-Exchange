const hre = require("hardhat");

async function main() {
  const HealthcareDataExchange = await hre.ethers.getContractFactory("HealthcareDataExchange");
  const exchange = await HealthcareDataExchange.deploy();

  await exchange.waitForDeployment();
  console.log(`HealthcareDataExchange deployed to: ${await exchange.getAddress()}`);
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});