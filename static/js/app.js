
"use strict";

// ==========================================
// PASSGUARD - DOM ELEMENTS
// ==========================================

const analysisForm = document.getElementById("analysis-form");
const passwordInput = document.getElementById("password");
const togglePassword = document.getElementById("toggle-password");
const analysisResults = document.getElementById("analysis-results");
const analysisError = document.getElementById("analysis-error");

const generateButton = document.getElementById("generate-button");
const copyButton = document.getElementById("copy-button");

const liveStrengthFill = document.getElementById("live-strength-fill");
const liveStrengthText = document.getElementById("live-strength-text");
const liveStrengthBar = document.getElementById("live-strength-bar");


// ==========================================
// HELPER FUNCTIONS
// ==========================================

function showError(message) {
    if (!analysisError) return;

    analysisError.textContent = message;
    analysisError.hidden = false;
}

function clearError() {
    if (!analysisError) return;

    analysisError.textContent = "";
    analysisError.hidden = true;
}

function formatGuessTime(value) {
    if (typeof value !== "string") {
        return String(value ?? "Unavailable");
    }

    return value;
}

function addResult(container, message, type = "") {
    if (!container) return;

    const item = document.createElement("div");
    item.className = type ? `result-item ${type}` : "result-item";
    item.textContent = message;

    container.appendChild(item);
}

async function postJSON(url, data) {
    const response = await fetch(url, {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify(data)
    });

    const result = await response.json();

    if (!response.ok) {
        throw new Error(result.error || "Request failed.");
    }

    return result;
}


// ==========================================
// LIVE PASSWORD / PASSPHRASE STRENGTH
// ==========================================

function updateLiveStrength() {
    if (!passwordInput || !liveStrengthFill ||
        !liveStrengthText || !liveStrengthBar) {
        return;
    }

    const value = passwordInput.value.trim();

    let score = 0;
    let label = "Weak";
    let color = "#ff647c";

    if (!value) {
        label = "Not entered";
        color = "#32d5ff";
    } else {
        // Detect a possible multiword passphrase.
        const words = value
            .split(/[^a-zA-Z]+/)
            .filter(Boolean);

        const looksLikePassphrase =
            /[^a-zA-Z]/.test(value) &&
            words.length >= 4 &&
            words.length <= 8;

        if (looksLikePassphrase) {
            // Four EFF words: approximately 51.70 bits.
            // Five EFF words: approximately 64.63 bits.
            // Six EFF words: approximately 77.55 bits.

            if (words.length === 4) {
                score = 4;
                label = "Medium";
                color = "#ffc857";
            } else {
                score = 6;
                label = "Strong";
                color = "#20dfa0";
            }
        } else {
            // Traditional password scoring.
            if (value.length >= 8) score++;
            if (value.length >= 12) score++;
            if (/[a-z]/.test(value)) score++;
            if (/[A-Z]/.test(value)) score++;
            if (/[0-9]/.test(value)) score++;
            if (/[^a-zA-Z0-9]/.test(value)) score++;

            if (score >= 5) {
                label = "Strong";
                color = "#20dfa0";
            } else if (score >= 3) {
                label = "Medium";
                color = "#ffc857";
            }
        }
    }

    liveStrengthFill.style.width = `${(score / 6) * 100}%`;
    liveStrengthFill.style.background = color;

    liveStrengthText.textContent = label;
    liveStrengthText.style.color = color;

    liveStrengthBar.setAttribute(
        "aria-valuenow",
        String(score)
    );
}

if (passwordInput) {
    passwordInput.addEventListener("input", updateLiveStrength);
    updateLiveStrength();
}


// ==========================================
// PASSWORD VISIBILITY
// ==========================================

if (togglePassword && passwordInput) {
    togglePassword.addEventListener("click", () => {
        const showing = passwordInput.type === "text";

        passwordInput.type = showing ? "password" : "text";

        togglePassword.setAttribute(
            "aria-label",
            showing ? "Show password" : "Hide password"
        );
    });
}


// ==========================================
// DISPLAY PASSWORD ANALYSIS
// ==========================================

function displayAnalysis(data) {
    if (!analysisResults) return;

    analysisResults.hidden = false;
    clearError();

    const score = Number(data.final_score) || 0;
    const strength = data.strength || "Unknown";
    const entropy = Number(data.entropy) || 0;

    const scoreValue = document.getElementById("score-value");
    const strengthText = document.getElementById("strength-text");
    const entropyValue = document.getElementById("entropy-value");
    const guessTime = document.getElementById("guess-time");

    if (scoreValue) {
        scoreValue.textContent = `${score}/6`;
    }

    if (strengthText) {
        strengthText.textContent = strength;
    }

    if (entropyValue) {
        entropyValue.textContent = `${entropy.toFixed(2)} bits`;
    }

    if (guessTime) {
        guessTime.textContent = formatGuessTime(data.guess_time);
    }

    // Security score ring.
    const ring = document.getElementById("score-ring");

    if (ring) {
        const degrees = Math.max(0, Math.min(6, score)) / 6 * 360;

        let ringColor = "#ff647c";

        if (strength.toLowerCase() === "strong") {
            ringColor = "#20dfa0";
        } else if (strength.toLowerCase() === "medium") {
            ringColor = "#ffc857";
        }

        ring.style.background =
            `conic-gradient(${ringColor} ${degrees}deg, #26364c ${degrees}deg)`;
    }

    // Strength badge.
    const badge = document.getElementById("strength-badge");

    if (badge) {
        badge.textContent = strength;
        badge.className = "";

        badge.classList.add(
            `strength-${strength.toLowerCase()}`
        );
    }

    // Analysis type and word count.
    const analysisType = document.getElementById("analysis-type");
    const wordCountElement = document.getElementById("word-count-result");

    if (analysisType) {
        analysisType.textContent =
            data.analysis_type === "passphrase"
                ? "Passphrase Analysis"
                : "Password Analysis";
    }

    if (wordCountElement) {
        wordCountElement.textContent =
            data.word_count !== undefined
                ? `${data.word_count} words`
                : "Not applicable";
    }

    // Risk and pattern information.
    const riskContainer = document.getElementById("risk-results");

    if (riskContainer) {
        riskContainer.replaceChildren();

        const patterns = Array.isArray(data.patterns)
            ? data.patterns
            : [];

        if (patterns.length === 0) {
            addResult(riskContainer, "No suspicious patterns detected.", "success");
        } else {
            patterns.forEach(pattern => {
                addResult(riskContainer, pattern, "warning");
            });
        }
    }

    // Breach information.
    const breachContainer = document.getElementById("breach-results");

    if (breachContainer) {
        breachContainer.replaceChildren();

        const breach = data.breach_result || {};

        if (breach.status === "not_found") {
            addResult(
                breachContainer,
                "No match found in the returned breach data.",
                "success"
            );
        } else if (breach.status === "found") {
            addResult(
                breachContainer,
                `Found in breaches: ${breach.count} occurrences.`,
                "danger"
            );
        } else {
            addResult(
                breachContainer,
                breach.message || "Breach check unavailable.",
                "warning"
            );
        }

        if (breach.cache) {
            addResult(
                breachContainer,
                `Cache: ${breach.cache}`,
                "info"
            );
        }
    }

    // Recommendations.
    const recommendations = document.getElementById("recommendations");

    if (recommendations) {
        recommendations.replaceChildren();

        const tips = Array.isArray(data.tips) ? data.tips : [];

        if (tips.length === 0) {
            addResult(
                recommendations,
                "No additional recommendations.",
                "success"
            );
        } else {
            tips.forEach(tip => {
                addResult(recommendations, tip);
            });
        }
    }
}


// ==========================================
// PASSWORD ANALYSIS FORM
// ==========================================

if (analysisForm && passwordInput) {
    analysisForm.addEventListener("submit", async event => {
        event.preventDefault();

        const password = passwordInput.value;

        if (!password) {
            showError("Please enter a password or passphrase.");
            return;
        }

        if (password.length > 1024) {
            showError("Password is too long.");
            return;
        }

        const submitButton = analysisForm.querySelector(
            'button[type="submit"]'
        );

        const originalText = submitButton
            ? submitButton.textContent
            : "";

        if (submitButton) {
            submitButton.disabled = true;
            submitButton.textContent = "Analysing...";
        }

        analysisResults.hidden = true;
        clearError();

        try {
            const result = await postJSON("/api/analyze", {
                password: password
            });

            displayAnalysis(result);

        } catch (error) {
            showError(error.message || "Password analysis failed.");

        } finally {
            // Clear the submitted credential from the input.
            passwordInput.value = "";
            updateLiveStrength();

            if (submitButton) {
                submitButton.disabled = false;
                submitButton.textContent = originalText;
            }
        }
    });
}


// ==========================================
// PASSPHRASE GENERATOR
// ==========================================

if (generateButton) {
    generateButton.addEventListener("click", async () => {
        const wordCountElement = document.getElementById("word-count");
        const separatorElement = document.getElementById("separator");

        const wordCount = wordCountElement
            ? Number(wordCountElement.value)
            : 6;

        const separator = separatorElement
            ? separatorElement.value
            : "-";

        const originalText = generateButton.textContent;

        generateButton.disabled = true;
        generateButton.textContent = "Generating...";

        const message = document.getElementById("generator-message");
        const generatedAnalysis = document.getElementById("generated-analysis");
        const generatedPhrase = document.getElementById("generated-phrase");

        if (message) {
            message.textContent = "";
        }

        if (generatedAnalysis) {
            generatedAnalysis.hidden = true;
        }

        try {
            const data = await postJSON("/api/generate", {
                word_count: wordCount,
                separator: separator
            });

            if (generatedPhrase) {
                generatedPhrase.textContent = data.passphrase;
            }

            const generatedEntropy = document.getElementById(
                "generated-entropy"
            );

            if (generatedEntropy) {
                generatedEntropy.textContent =
                    `${Number(data.entropy).toFixed(2)} bits`;
            }

            if (copyButton) {
                copyButton.disabled = false;
            }

            // Display generated passphrase analysis.
            const result = data.analysis;

            if (result && generatedAnalysis) {
                generatedAnalysis.hidden = false;

                const resultContainer = document.getElementById(
                    "generated-analysis-results"
                );

                if (resultContainer) {
                    resultContainer.replaceChildren();

                    addResult(
                        resultContainer,
                        `Strength: ${result.strength}`,
                        "success"
                    );

                    addResult(
                        resultContainer,
                        `Score: ${result.final_score}/6`
                    );

                    addResult(
                        resultContainer,
                        `Entropy: ${Number(result.entropy).toFixed(2)} bits`
                    );

                    addResult(
                        resultContainer,
                        `Breach status: ${result.breach_result.status}`
                    );

                    addResult(
                        resultContainer,
                        `Cache: ${result.breach_result.cache || "Unavailable"}`
                    );
                }
            }

            if (message) {
                message.textContent = "Passphrase generated successfully.";
            }

        } catch (error) {
            if (message) {
                message.textContent =
                    error.message || "Passphrase generation failed.";
            }

        } finally {
            generateButton.disabled = false;
            generateButton.textContent = originalText;
        }
    });
}


// ==========================================
// COPY PASSPHRASE
// ==========================================

if (copyButton) {
    copyButton.addEventListener("click", async () => {
        const generatedPhrase = document.getElementById(
            "generated-phrase"
        );

        const phrase = generatedPhrase
            ? generatedPhrase.textContent.trim()
            : "";

        const message = document.getElementById("generator-message");

        if (!phrase) {
            if (message) {
                message.textContent = "Generate a passphrase first.";
            }
            return;
        }

        try {
            await navigator.clipboard.writeText(phrase);

            if (message) {
                message.textContent = "Passphrase copied successfully!";
            }

        } catch (error) {
            if (message) {
                message.textContent =
                    "Clipboard unavailable. Please copy the phrase manually.";
            }
        }
    });
}
