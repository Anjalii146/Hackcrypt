const hre = require("hardhat");
const fs = require("fs");
const path = require("path");

async function main() {
    console.log("🚀 Deploying OuroborosLog contract...");

    const OuroborosLog = await hre.ethers.getContractFactory("OuroborosLog");
    const contract = await OuroborosLog.deploy();

    await contract.waitForDeployment();
    const address = await contract.getAddress();

    console.log(`✅ OuroborosLog deployed to: ${address}`);

    // Save contract address to .env
    const envPath = path.join(__dirname, "../../.env");
    let envContent = "";

    if (fs.existsSync(envPath)) {
        envContent = fs.readFileSync(envPath, "utf8");
        // Update existing CONTRACT_ADDRESS or add it
        if (envContent.includes("CONTRACT_ADDRESS=")) {
            envContent = envContent.replace(
                /CONTRACT_ADDRESS=.*/,
                `CONTRACT_ADDRESS=${address}`
            );
        } else {
            envContent += `\nCONTRACT_ADDRESS=${address}\n`;
        }
    } else {
        // Copy from .env.example
        const examplePath = path.join(__dirname, "../../.env.example");
        if (fs.existsSync(examplePath)) {
            envContent = fs.readFileSync(examplePath, "utf8");
            envContent += `\nCONTRACT_ADDRESS=${address}\n`;
        }
    }

    fs.writeFileSync(envPath, envContent);
    console.log(`📝 Contract address saved to .env`);

    // Save ABI for frontend
    const artifact = await hre.artifacts.readArtifact("OuroborosLog");
    const abiPath = path.join(__dirname, "../../dashboard/src/lib/contract-abi.json");

    fs.mkdirSync(path.dirname(abiPath), { recursive: true });
    fs.writeFileSync(abiPath, JSON.stringify(artifact.abi, null, 2));

    console.log(`📦 Contract ABI saved to dashboard/src/lib/contract-abi.json`);
    console.log("\n✨ Deployment complete!");
}

main().catch((error) => {
    console.error(error);
    process.exitCode = 1;
});
