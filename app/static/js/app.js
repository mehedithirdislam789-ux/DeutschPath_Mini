
/* =========================================
   DEUTSCHPATH MINI
   JavaScript Functionality
   Four-Page Navigation
========================================= */

"use strict";

// =========================================
// APPLICATION STATE
// =========================================

let currentQuestion = null;
let answerSubmitted = false;

// =========================================
// HTML ELEMENTS
// =========================================

const vocabularyForm = document.getElementById("vocabulary-form");
const germanWordInput = document.getElementById("german-word");
const englishMeaningInput = document.getElementById("english-meaning");
const vocabularyMessage = document.getElementById("vocabulary-message");
const vocabularyTableBody = document.getElementById(
    "vocabulary-table-body"
);

const newQuestionButton = document.getElementById(
    "new-question-button"
);
const quizQuestionContainer = document.getElementById(
    "quiz-question-container"
);
const quizGermanWord = document.getElementById("quiz-german-word");
const quizOptions = document.getElementById("quiz-options");
const quizAnswerForm = document.getElementById("quiz-answer-form");
const submitAnswerButton = document.getElementById(
    "submit-answer-button"
);
const quizFeedback = document.getElementById("quiz-feedback");

// =========================================
// HELPER FUNCTIONS
// =========================================

async function apiRequest(url, options = {}) {
    let response;

    try {
        response = await fetch(url, options);
    } catch (error) {
        throw new Error(
            "Unable to connect to the application server."
        );
    }

    let data = null;

    try {
        data = await response.json();
    } catch (error) {
        if (!response.ok) {
            throw new Error("The server returned an error.");
        }
    }

    if (!response.ok) {
        throw new Error(
            data?.detail ||
            data?.message ||
            "Something went wrong."
        );
    }

    return data;
}

function showMessage(element, message, type = "success") {
    if (!element) return;

    element.textContent = message;
    element.className = `feedback-message ${type}`;
}

function clearMessage(element) {
    if (!element) return;

    element.textContent = "";
    element.className = "feedback-message";
}

// =========================================
// VOCABULARY
// =========================================

async function loadVocabulary() {
    try {
        const words = await apiRequest("/api/vocabulary");

        vocabularyTableBody.replaceChildren();

        if (words.length === 0) {
            const row = document.createElement("tr");
            const cell = document.createElement("td");

            cell.colSpan = 3;
            cell.textContent = "No vocabulary added yet.";

            row.appendChild(cell);
            vocabularyTableBody.appendChild(row);
            return;
        }

        words.forEach((word) => {
            const row = document.createElement("tr");

            const idCell = document.createElement("td");
            idCell.textContent = word.id;

            const germanCell = document.createElement("td");
            germanCell.textContent = word.german_word;

            const englishCell = document.createElement("td");
            englishCell.textContent = word.english_meaning;

            row.appendChild(idCell);
            row.appendChild(germanCell);
            row.appendChild(englishCell);

            vocabularyTableBody.appendChild(row);
        });
    } catch (error) {
        showMessage(
            vocabularyMessage,
            error.message,
            "error"
        );
    }
}

if (vocabularyForm) {
    vocabularyForm.addEventListener("submit", async (event) => {
        event.preventDefault();

        clearMessage(vocabularyMessage);

        const germanWord = germanWordInput.value.trim();
        const englishMeaning = englishMeaningInput.value.trim();

        if (!germanWord || !englishMeaning) {
            showMessage(
                vocabularyMessage,
                "Please enter both words.",
                "error"
            );
            return;
        }

        const addButton = document.getElementById("add-word-button");

        addButton.disabled = true;
        addButton.textContent = "Adding...";

        try {
            await apiRequest("/api/vocabulary", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    german_word: germanWord,
                    english_meaning: englishMeaning
                })
            });

            vocabularyForm.reset();

            showMessage(
                vocabularyMessage,
                "Vocabulary added successfully!"
            );

            await loadVocabulary();
            await loadProgress();

        } catch (error) {
            showMessage(
                vocabularyMessage,
                error.message,
                "error"
            );
        } finally {
            addButton.disabled = false;
            addButton.textContent = "Add Vocabulary";
        }
    });
}

// =========================================
// QUIZ
// =========================================

async function generateQuestion() {
    clearMessage(quizFeedback);

    newQuestionButton.disabled = true;
    newQuestionButton.textContent = "Generating...";

    try {
        const question = await apiRequest("/api/quiz/question");

        currentQuestion = question;
        answerSubmitted = false;

        quizGermanWord.textContent = question.german_word;
        quizOptions.replaceChildren();

        question.options.forEach((option, index) => {
            const label = document.createElement("label");
            label.className = "quiz-option";

            const radio = document.createElement("input");
            radio.type = "radio";
            radio.name = "quiz-answer";
            radio.value = option;
            radio.required = true;

            const text = document.createElement("span");
            text.textContent = option;

            label.appendChild(radio);
            label.appendChild(text);

            quizOptions.appendChild(label);
        });

        quizQuestionContainer.hidden = false;
        submitAnswerButton.disabled = false;

    } catch (error) {
        showMessage(
            quizFeedback,
            error.message,
            "error"
        );
    } finally {
        newQuestionButton.disabled = false;
        newQuestionButton.textContent = "Generate Question";
    }
}

if (newQuestionButton) {
    newQuestionButton.addEventListener(
        "click",
        generateQuestion
    );
}

if (quizAnswerForm) {
    quizAnswerForm.addEventListener("submit", async (event) => {
        event.preventDefault();

        if (!currentQuestion || answerSubmitted) {
            return;
        }

        const selectedAnswer = document.querySelector(
            'input[name="quiz-answer"]:checked'
        );

        if (!selectedAnswer) {
            showMessage(
                quizFeedback,
                "Please select an answer.",
                "error"
            );
            return;
        }

        submitAnswerButton.disabled = true;

        try {
            const result = await apiRequest("/api/quiz/answer", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    question_id: currentQuestion.question_id,
                    answer: selectedAnswer.value
                })
            });

            answerSubmitted = true;

            if (result.is_correct) {
                showMessage(
                    quizFeedback,
                    "Correct! Well done!",
                    "success"
                );
            } else {
                showMessage(
                    quizFeedback,
                    `Incorrect. Correct answer: ${result.correct_answer}`,
                    "error"
                );
            }

            await loadProgress();

        } catch (error) {
            showMessage(
                quizFeedback,
                error.message,
                "error"
            );

            submitAnswerButton.disabled = false;
        }
    });
}

// =========================================
// LEARNING PROGRESS
// =========================================

async function loadProgress() {
    try {
        const progress = await apiRequest(
            "/api/progress"
        );

        document.getElementById(
            "total-words"
        ).textContent = progress.total_words;

        document.getElementById(
            "total-attempts"
        ).textContent = progress.total_attempts;

        document.getElementById(
            "accuracy-percentage"
        ).textContent = `${progress.accuracy_percentage}%`;

        document.getElementById(
            "words-practised"
        ).textContent = progress.words_practised;

        document.getElementById(
            "correct-answers"
        ).textContent = progress.correct_answers;

        document.getElementById(
            "incorrect-answers"
        ).textContent = progress.incorrect_answers;

        const progressBar = document.getElementById(
            "accuracy-progress"
        );

        const progressFill = document.getElementById(
            "accuracy-progress-fill"
        );

        progressBar.setAttribute(
            "aria-valuenow",
            progress.accuracy_percentage
        );

        progressFill.style.width =
            `${progress.accuracy_percentage}%`;

        document.getElementById(
            "progress-summary"
        ).textContent =
            `You have answered ${progress.correct_answers} out of ` +
            `${progress.total_attempts} quiz questions correctly. ` +
            `Your accuracy is ${progress.accuracy_percentage}%.`;

    } catch (error) {
        console.error("Unable to load learning progress:", error);
    }
}

// =========================================
// FOUR-PAGE NAVIGATION
// =========================================

const navigationLinks = document.querySelectorAll(".nav-link");

const pageSections = document.querySelectorAll(".page-section");

const pageTitles = {
    dashboard: "Learning Dashboard",
    vocabulary: "Vocabulary",
    quiz: "Practice Quiz",
    progress: "Learning Progress"
};

function showPage(pageId) {
    const activePage = Object.prototype.hasOwnProperty.call(
        pageTitles,
        pageId
    )
        ? pageId
        : "dashboard";

    // Show ONLY the selected page.
    pageSections.forEach((section) => {
        const isSelected = section.id === activePage;

        section.hidden = !isSelected;

        // Prevent existing CSS from showing inactive pages.
        if (isSelected) {
            section.style.removeProperty("display");
        } else {
            section.style.setProperty(
                "display",
                "none",
                "important"
            );
        }
    });

    // Update the lime-green sidebar selection.
    navigationLinks.forEach((link) => {
        const isActive =
            link.getAttribute("href") === `#${activePage}`;

        link.classList.toggle("active", isActive);

        if (isActive) {
            link.setAttribute("aria-current", "page");
        } else {
            link.removeAttribute("aria-current");
        }
    });

    // Update the existing page title.
    const headerTitle = document.querySelector(
        ".top-header h2"
    );

    if (headerTitle) {
        headerTitle.textContent = pageTitles[activePage];
    }

    window.scrollTo(0, 0);
}

// Handle sidebar clicks.
navigationLinks.forEach((link) => {
    link.addEventListener("click", (event) => {
        const pageId = link.getAttribute("href").substring(1);

        event.preventDefault();

        if (window.location.hash !== `#${pageId}`) {
            window.location.hash = pageId;
        }

        showPage(pageId);
    });
});

// Handle browser back and forward navigation.
window.addEventListener("hashchange", () => {
    const pageId = window.location.hash.substring(1);
    showPage(pageId);
});

// Open the selected page or Dashboard by default.
showPage(window.location.hash.substring(1));

// =========================================
// INITIAL PAGE LOAD
// =========================================

async function initializeApplication() {
    await Promise.all([
        loadVocabulary(),
        loadProgress()
    ]);
}

initializeApplication();
