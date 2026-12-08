
const { chromium } = require("playwright");
const fs = require("fs");
const { parse } = require("csv-parse/sync");

// CONFIGURATION
const TARGET_URL = "http://localhost:8000/Pokemon-stats-ability-moves.html";
const CSV_FILE = "pokemon_shwdn.csv";
const REPORT_FILE = "test-report.csv";
const WAIT_AFTER_LOAD = 1500;

async function runTests() {
    const rows = parse(
        fs.readFileSync(CSV_FILE, "utf8"),
        {
            columns: true,
            skip_empty_lines: true,
            bom: true,
            trim: true
        }
    );

    const browser = await chromium.launch({
        headless: true
    });

    const reports = [];

    for (let i = 0; i < rows.length; i++) {
        const params = new URLSearchParams();

        for (const [key, value] of Object.entries(rows[i])) {
            if (value !== undefined && value !== "") {
                params.set(key, value);
            }
        }

        const url = new URL(TARGET_URL);
        url.search = params.toString();

        const errors = [];

        const context = await browser.newContext();
        const page = await context.newPage();

        // Capture JavaScript errors
        page.on("pageerror", error => {
            errors.push("JS ERROR: " + error.message);
        });

        // Capture console errors
        page.on("console", message => {
            if (message.type() === "error") {
                errors.push("CONSOLE: " + message.text());
            }
        });

        // Capture failed network requests
        page.on("requestfailed", request => {
            errors.push(
                "REQUEST FAILED: " +
                request.url() + " - " +
                request.failure()?.errorText
            );
        });

        // Capture HTTP errors
        page.on("response", response => {
            if (response.status() >= 400) {
                errors.push(
                    "HTTP " + response.status() +
                    ": " + response.url()
                );
            }
        });

        console.log(`Testing ${i + 1}/${rows.length}`);

        try {
            await page.goto(url.href, {
                waitUntil: "load",
                timeout: 30000
            });

            // Allow delayed JavaScript to execute
            await page.waitForTimeout(WAIT_AFTER_LOAD);
            const movesContainer = page.locator("#moves-container");

            const exists = await movesContainer.count();

            if (exists === 0) {
                errors.push('MISSING ELEMENT: #moves-container not found');
            } else {
                const children = await movesContainer.locator(":scope > *").count();
            
                if (children === 0) {
                    errors.push('#moves-container exists but has no children');
                }
            }
        } catch (error) {
            errors.push("PAGE LOAD: " + error.message);
        }

        const status = errors.length === 0 ? "PASS" : "FAIL";

        reports.push({
            test: i + 1,
            status,
            parameters: params.toString(),
            url: url.href,
            errors: errors.join(" | ") || "No errors detected"
        });

        if (status == 'FAIL'){
            console.log(
                `${status}: ${url.href}`
            );
        }
        await context.close();
    }

    await browser.close();

    // Generate CSV report
    const header = [
        "Test",
        "Status",
        "Parameters",
        "URL",
        "Errors"
    ];

    const output = [
        header,
        ...reports.map(r => [
            r.test,
            r.status,
            r.parameters,
            r.url,
            r.errors
        ])
    ].map(row =>
        row.map(value =>
            '"' + String(value).replace(/"/g, '""') + '"'
        ).join(",")
    ).join("\n");

    fs.writeFileSync(REPORT_FILE, "\uFEFF" + output);

    // Final summary
    const passed = reports.filter(r => r.status === "PASS").length;
    const failed = reports.filter(r => r.status === "FAIL").length;

    console.log("\n========== TEST SUMMARY ==========");
    console.log("Total tests: " + reports.length);
    console.log("Passed:      " + passed);
    console.log("Failed:      " + failed);
    console.log("Report:      " + REPORT_FILE);
}

runTests().catch(console.error);
