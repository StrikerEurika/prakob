const form = document.getElementById("spell-form");
const inputEl = document.getElementById("khmer-input");
const spellBtn = document.getElementById("spell-btn");
const voiceSelect = document.getElementById("voice-select");
const backendSelect = document.getElementById("backend-select");
const rateRange = document.getElementById("rate-range");
const rateDisplay = document.getElementById("rate-display");
const exampleChips = document.getElementById("example-chips");

const errorBanner = document.getElementById("error-banner");
const warningBanner = document.getElementById("warning-banner");
const resultsArea = document.getElementById("results-area");
const ttsMetaBadge = document.getElementById("tts-meta-badge");
const audioPlayerWrap = document.getElementById("audio-player-wrap");
const audioPlayer = document.getElementById("audio-player");
const ttsTextOutput = document.getElementById("tts-text-output");
const ssmlOutput = document.getElementById("ssml-output");
const toggleSsmlBtn = document.getElementById("toggle-ssml-btn");
const copyTemplateBtn = document.getElementById("copy-template-btn");
const wordSummaryBadge = document.getElementById("word-summary-badge");
const syllablesGrid = document.getElementById("syllables-grid");
const unicodeStrip = document.getElementById("unicode-strip");

function formatRate(val) {
    const num = Number(val);
    return num > 0 ? `+${num}%` : `${num}%`;
}

rateRange.addEventListener("input", () => {
    rateDisplay.textContent = formatRate(rateRange.value);
});

toggleSsmlBtn.addEventListener("click", () => {
    const hidden = ssmlOutput.classList.toggle("hidden");
    toggleSsmlBtn.textContent = hidden ? "Show SSML" : "Hide SSML";
});

copyTemplateBtn.addEventListener("click", async () => {
    const text = ttsTextOutput.textContent || "";
    if (!text) return;
    try {
        await navigator.clipboard.writeText(text);
        copyTemplateBtn.textContent = "Copied!";
        setTimeout(() => {
            copyTemplateBtn.textContent = "Copy Text";
        }, 1500);
    } catch {
        copyTemplateBtn.textContent = "Copy failed";
    }
});

function createSlotPill(label, khmerValue, cls) {
    const span = document.createElement("span");
    span.className = `slot-pill ${cls}`;
    const lbl = document.createElement("span");
    lbl.textContent = `${label}:`;
    const val = document.createElement("span");
    val.className = "kh";
    val.textContent = khmerValue;
    span.append(lbl, val);
    return span;
}

function renderSyllables(data) {
    syllablesGrid.innerHTML = "";
    unicodeStrip.innerHTML = "";

    const syllables = data.syllables || [];
    wordSummaryBadge.textContent = `${data.words.length} word(s) · ${syllables.length} syllable(s)`;

    for (const syl of syllables) {
        const card = document.createElement("article");
        card.className = "syllable-card";

        const top = document.createElement("div");
        top.className = "syllable-top";
        const raw = document.createElement("span");
        raw.className = "syllable-raw";
        raw.textContent = syl.raw;
        const tag = document.createElement("span");
        tag.className = "pattern-tag";
        tag.textContent = `Pattern ${syl.pattern_id}`;
        top.append(raw, tag);

        const pills = document.createElement("div");
        pills.className = "slot-pills";
        pills.append(createSlotPill("Initial", syl.initial, "slot-initial"));
        if (syl.subscript) {
            const subDisplay = syl.extra_subscripts?.length
                ? [syl.subscript, ...syl.extra_subscripts].join(" + ")
                : syl.subscript;
            pills.append(createSlotPill("Coeng ជើង", subDisplay, "slot-subscript"));
        }
        if (syl.shifter) {
            pills.append(createSlotPill("Shifter", syl.shifter, "slot-shifter"));
        }
        if (syl.vowel) {
            const vowelLabel = syl.vowel_name ? `${syl.vowel} (${syl.vowel_name})` : syl.vowel;
            pills.append(createSlotPill("Vowel", vowelLabel, "slot-vowel"));
        }
        if (syl.final) {
            const finLabel = syl.final_subscript ? `${syl.final}្${syl.final_subscript}` : syl.final;
            pills.append(createSlotPill("Final", finLabel, "slot-final"));
        }
        if (syl.diacritic) {
            pills.append(createSlotPill("Mark", syl.diacritic, "slot-diacritic"));
        }

        const stepsList = document.createElement("ul");
        stepsList.className = "steps-list";
        for (const step of syl.steps || []) {
            const li = document.createElement("li");
            li.className = "step-item";
            const left = document.createElement("span");
            left.textContent = step.template_fragment.split(",")[0];
            const right = document.createElement("span");
            right.className = "step-partial";
            right.textContent = step.partial_result;
            li.append(left, right);
            stepsList.append(li);
        }

        card.append(top, pills, stepsList);
        syllablesGrid.append(card);

        for (const cp of syl.codepoints || []) {
            const cell = document.createElement("div");
            cell.className = `cp-cell${cp.invisible ? " cp-invisible" : ""}`;

            const ch = document.createElement("div");
            ch.className = "cp-char";
            ch.textContent = cp.invisible ? "◌្" : cp.char;

            const hex = document.createElement("div");
            hex.className = "cp-hex";
            hex.textContent = cp.codepoint;

            const name = document.createElement("div");
            name.className = "cp-name";
            name.textContent = cp.name;

            cell.append(ch, hex, name);
            unicodeStrip.append(cell);
        }
    }
}

async function runSpell({ autoplay = true } = {}) {
    const text = inputEl.value.trim();
    if (!text) return;

    errorBanner.classList.add("hidden");
    warningBanner.classList.add("hidden");
    spellBtn.disabled = true;

    try {
        const resp = await fetch("/api/spell", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                text,
                tts_backend: backendSelect.value,
                voice: voiceSelect.value,
                rate: formatRate(rateRange.value),
                include_audio: backendSelect.value !== "none",
            }),
        });

        const data = await resp.json();
        if (!resp.ok) {
            throw new Error(data.detail || "Failed to process Khmer text.");
        }

        ttsTextOutput.textContent = data.full_tts_text;
        ssmlOutput.textContent = data.ssml || "";

        const cacheTag = data.audio_cached ? " (cached)" : "";
        ttsMetaBadge.textContent =
            data.tts_backend_used === "none" ? "Text & SSML only" : `TTS: ${data.tts_backend_used}${cacheTag}`;

        if (data.warning) {
            warningBanner.textContent = data.warning;
            warningBanner.classList.remove("hidden");
        }

        if (data.audio_url) {
            audioPlayer.src = data.audio_url;
            audioPlayerWrap.classList.remove("hidden");
            if (autoplay) {
                audioPlayer.play().catch(() => {});
            }
        } else {
            audioPlayer.removeAttribute("src");
            audioPlayerWrap.classList.add("hidden");
        }

        renderSyllables(data);
        resultsArea.classList.remove("hidden");
    } catch (err) {
        errorBanner.textContent = err.message;
        errorBanner.classList.remove("hidden");
    } finally {
        spellBtn.disabled = false;
    }
}

form.addEventListener("submit", e => {
    e.preventDefault();
    runSpell({ autoplay: true });
});

async function loadExamples() {
    try {
        const resp = await fetch("/api/examples");
        const data = await resp.json();
        for (const item of data.examples || []) {
            const btn = document.createElement("button");
            btn.type = "button";
            btn.className = "example-chip";
            btn.title = `${item.category}: ${item.meaning}`;

            const wordSpan = document.createElement("span");
            wordSpan.textContent = item.word;
            const subSpan = document.createElement("span");
            subSpan.className = "chip-sub";
            subSpan.textContent = item.meaning;

            btn.append(wordSpan, subSpan);
            btn.addEventListener("click", () => {
                inputEl.value = item.word;
                runSpell({ autoplay: true });
            });
            exampleChips.append(btn);
        }
    } catch {
        // Examples are optional convenience chips
    }
}

loadExamples();
runSpell({ autoplay: false });
