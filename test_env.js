import 'dotenv/config';

if (process.env.GITHUB_TOKEN) {
    console.log("SUCCESS: GITHUB_TOKEN is loaded correctly.");
    console.log("Token starts with:", process.env.GITHUB_TOKEN.substring(0, 4));
} else {
    console.error("ERROR: GITHUB_TOKEN not found in environment.");
    process.exit(1);
}
