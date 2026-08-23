// ============================================================
// ELEMENTS
// ============================================================

const form = document.getElementById("checkinForm");

const qrInput = document.getElementById("qrCode");

const checkinButton =
    document.getElementById("checkinButton");

const statusPanel =
    document.getElementById("statusPanel");

const statusIcon =
    document.getElementById("statusIcon");

const statusKicker =
    document.getElementById("statusKicker");

const statusTitle =
    document.getElementById("statusTitle");

const statusMessage =
    document.getElementById("statusMessage");

const progress =
    document.getElementById("progress");

const progressFill =
    document.getElementById("progressFill");

const attendeeBox =
    document.getElementById("attendeeBox");

const attendeeName =
    document.getElementById("attendeeName");

const jobId =
    document.getElementById("jobId");

const resetButton =
    document.getElementById("resetButton");

const cardTitle =
    document.getElementById("cardTitle");

const stepBadge =
    document.getElementById("stepBadge");


// Registration elements

const registerPrompt =
    document.getElementById("registerPrompt");

const showRegisterButton =
    document.getElementById("showRegisterButton");

const registrationForm =
    document.getElementById("registrationForm");

const registrationName =
    document.getElementById("registrationName");

const registerButton =
    document.getElementById("registerButton");

const backToCheckinButton =
    document.getElementById("backToCheckinButton");

const registrationSuccess =
    document.getElementById("registrationSuccess");

const registrationWelcome =
    document.getElementById("registrationWelcome");

const registeredQrCode =
    document.getElementById("registeredQrCode");

const continueCheckinButton =
    document.getElementById("continueCheckinButton");


let pollingTimer = null;


// ============================================================
// CHECK-IN FORM
// ============================================================

form.addEventListener(
    "submit",
    async (event) => {

        event.preventDefault();

        const qrCode =
            qrInput.value.trim();

        if (!qrCode) {

            showError(
                "QR code required",
                "Please enter your attendee QR code."
            );

            return;
        }

        await startCheckIn(qrCode);

    }
);


// ============================================================
// SHOW REGISTRATION
// ============================================================

showRegisterButton.addEventListener(
    "click",
    () => {

        form.classList.add("hidden");

        registerPrompt.classList.add("hidden");

        registrationForm.classList.remove("hidden");

        cardTitle.textContent =
            "Join Solstice 2026";

        stepBadge.textContent =
            "01";

        registrationName.focus();

    }
);


// ============================================================
// BACK TO CHECK-IN
// ============================================================

backToCheckinButton.addEventListener(
    "click",
    () => {

        registrationForm.classList.add("hidden");

        registrationSuccess.classList.add("hidden");

        form.classList.remove("hidden");

        registerPrompt.classList.remove("hidden");

        cardTitle.textContent =
            "Enter your QR code";

        stepBadge.textContent =
            "01";

        registrationName.value = "";

        qrInput.focus();

    }
);


// ============================================================
// REGISTRATION
// ============================================================

registrationForm.addEventListener(
    "submit",
    async (event) => {

        event.preventDefault();

        const name =
            registrationName.value.trim();

        if (!name) {

            showError(
                "Name required",
                "Please enter your full name."
            );

            return;
        }


        registerButton.disabled = true;

        registerButton.textContent =
            "Registering…";


        try {

            const response =
                await fetch("/register", {

                    method: "POST",

                    headers: {
                        "Content-Type":
                            "application/json"
                    },

                    body: JSON.stringify({
                        name: name
                    })

                });


            const data =
                await response.json();


            if (!response.ok) {

                throw new Error(
                    data.detail ||
                    "Registration failed."
                );

            }


            const attendee =
                data.attendee;


            registrationForm.classList.add(
                "hidden"
            );


            registrationSuccess.classList.remove(
                "hidden"
            );


            registrationWelcome.textContent =
                `Welcome, ${attendee.name}.`;


            registeredQrCode.textContent =
                attendee.qr_code;


            cardTitle.textContent =
                "Registration complete";


            stepBadge.textContent =
                "02";


        } catch (error) {

            console.error(
                "Registration error:",
                error
            );


            showError(
                "Registration failed",
                error.message ||
                "Unable to complete registration."
            );

        } finally {

            registerButton.disabled =
                false;

            registerButton.textContent =
                "Register & Continue →";

        }

    }
);


// ============================================================
// CONTINUE TO CHECK-IN
// ============================================================

continueCheckinButton.addEventListener(
    "click",
    async () => {

        const qrCode =
            registeredQrCode.textContent.trim();


        if (!qrCode) {

            showError(
                "QR code unavailable",
                "We could not retrieve your new QR code."
            );

            return;
        }


        registrationSuccess.classList.add(
            "hidden"
        );


        form.classList.remove(
            "hidden"
        );


        registerPrompt.classList.add(
            "hidden"
        );


        qrInput.value =
            qrCode;


        cardTitle.textContent =
            "Ready for check-in";


        stepBadge.textContent =
            "02";


        await startCheckIn(
            qrCode
        );

    }
);


// ============================================================
// START CHECK-IN
// ============================================================

async function startCheckIn(qrCode) {

    stopPolling();

    clearStatus();

    setLoading(true);

    showStatus();

    progress.classList.remove("hidden");

    setStep(1);


    statusKicker.textContent =
        "CHECK-IN REQUEST";


    statusTitle.textContent =
        "Verifying your registration…";


    statusMessage.textContent =
        "Please wait while we check your attendee details.";


    statusIcon.textContent =
        "◌";


    try {

        // ------------------------------------------------------
        // GET ATTENDEE
        // ------------------------------------------------------

        const attendeeResponse =
            await fetch(
                `/attendees/${encodeURIComponent(qrCode)}`
            );


        if (!attendeeResponse.ok) {

            if (
                attendeeResponse.status === 404
            ) {

                throw new Error(
                    "Attendee not found. Please check your QR code."
                );

            }


            throw new Error(
                "Unable to retrieve attendee information."
            );

        }


        const attendee =
            await attendeeResponse.json();


        displayAttendee(attendee);


        // ------------------------------------------------------
        // ALREADY CHECKED IN
        // ------------------------------------------------------

        if (
            (attendee.status || "")
                .toUpperCase() ===
            "CHECKED_IN"
        ) {

            handleAlreadyCheckedIn(
                attendee
            );

            return;

        }


        // ------------------------------------------------------
        // PENDING
        // ------------------------------------------------------

        if (
            (attendee.status || "")
                .toUpperCase() ===
            "PENDING"
        ) {

            handlePendingAttendee(
                attendee
            );


            pollAttendeeStatus(
                qrCode
            );


            return;

        }


        // ------------------------------------------------------
        // SEND CHECK-IN REQUEST
        // ------------------------------------------------------

        const checkInResponse =
            await fetch(
                `/check-in/${encodeURIComponent(qrCode)}`,
                {
                    method: "POST"
                }
            );


        const data =
            await checkInResponse.json();


        if (!checkInResponse.ok) {

            throw new Error(
                data.detail ||
                data.message ||
                "Unable to complete check-in."
            );

        }


        // ------------------------------------------------------
        // ALREADY CHECKED IN
        // ------------------------------------------------------

        if (
            data.status ===
            "already_checked_in"
        ) {

            handleAlreadyCheckedIn(
                data.attendee ||
                attendee
            );

            return;

        }


        // ------------------------------------------------------
        // PENDING
        // ------------------------------------------------------

        if (
            data.status ===
            "pending"
        ) {

            const currentAttendee =
                data.attendee ||
                attendee;


            displayAttendee(
                currentAttendee
            );


            if (data.job) {

                jobId.textContent =
                    data.job.job_id ||
                    "Processing";

            } else if (data.job_id) {

                jobId.textContent =
                    data.job_id;

            }


            handlePendingAttendee(
                currentAttendee
            );


            pollAttendeeStatus(
                qrCode
            );


            return;

        }


        throw new Error(
            data.message ||
            "Unexpected response from the check-in service."
        );


    } catch (error) {

        console.error(
            "Check-in error:",
            error
        );


        showError(
            "Check-in failed",
            error.message ||
            "Something went wrong. Please try again."
        );


    } finally {

        setLoading(false);

    }

}


// ============================================================
// POLL ATTENDEE STATUS
// ============================================================

function pollAttendeeStatus(qrCode) {

    stopPolling();

    let attempts = 0;

    const maxAttempts = 60;


    pollingTimer =
        setInterval(
            async () => {

                attempts++;


                try {

                    const response =
                        await fetch(
                            `/attendees/${encodeURIComponent(qrCode)}`
                        );


                    if (!response.ok) {

                        throw new Error(
                            "Unable to retrieve attendee status."
                        );

                    }


                    const data =
                        await response.json();


                    console.log(
                        "Attendee status:",
                        data
                    );


                    const status =
                        (data.status || "")
                            .toUpperCase();


                    // ------------------------------------------------
                    // PENDING
                    // ------------------------------------------------

                    if (
                        status ===
                        "PENDING"
                    ) {

                        handlePendingAttendee(
                            data
                        );

                        return;

                    }


                    // ------------------------------------------------
                    // CHECKED IN
                    // ------------------------------------------------

                    if (
                        status ===
                        "CHECKED_IN"
                    ) {

                        stopPolling();

                        displayAttendee(
                            data
                        );

                        handleCompletedCheckIn(
                            data
                        );

                        return;

                    }


                    // ------------------------------------------------
                    // TIMEOUT
                    // ------------------------------------------------

                    if (
                        attempts >=
                        maxAttempts
                    ) {

                        stopPolling();

                        showError(
                            "Confirmation timed out",
                            "The badge may have been printed, but we could not confirm the final check-in status."
                        );

                    }


                } catch (error) {

                    console.error(
                        "Status polling error:",
                        error
                    );


                    if (
                        attempts >=
                        maxAttempts
                    ) {

                        stopPolling();

                        showError(
                            "Connection problem",
                            "We could not confirm the final badge status."
                        );

                    }

                }

            },
            1000
        );

}


// ============================================================
// DISPLAY ATTENDEE
// ============================================================

function displayAttendee(attendee) {

    if (!attendee) {
        return;
    }


    const name =
        attendee.name ||
        attendee.full_name ||
        "Attendee";


    attendeeName.textContent =
        name;


    if (
        attendee.print_job_id
    ) {

        jobId.textContent =
            attendee.print_job_id;

    }


    attendeeBox.classList.remove(
        "hidden"
    );

}


// ============================================================
// PENDING
// ============================================================

function handlePendingAttendee(
    attendee
) {

    displayAttendee(
        attendee
    );


    showStatus();

    progress.classList.remove(
        "hidden"
    );


    statusPanel.classList.remove(
        "success",
        "error"
    );


    setStep(2);


    statusKicker.textContent =
        "PRINT REQUEST";


    statusTitle.textContent =
        "Badge is being prepared…";


    statusMessage.textContent =
        "Your print request is still pending. Please wait for confirmation.";


    statusIcon.textContent =
        "◌";


    progressFill.style.width =
        "65%";

}


// ============================================================
// ALREADY CHECKED IN
// ============================================================

function handleAlreadyCheckedIn(
    attendee
) {

    stopPolling();

    displayAttendee(
        attendee
    );


    showStatus();

    progress.classList.remove(
        "hidden"
    );


    statusPanel.classList.remove(
        "error"
    );


    statusPanel.classList.add(
        "success"
    );


    setStep(3);


    progressFill.style.width =
        "100%";


    statusIcon.textContent =
        "✓";


    statusKicker.textContent =
        "ALREADY CHECKED IN";


    statusTitle.textContent =
        "Your badge has already been printed.";


    statusMessage.textContent =
        "This attendee has already completed the Solstice check-in process.";


    resetButton.classList.remove(
        "hidden"
    );


    cardTitle.textContent =
        "Check-in complete";


    stepBadge.textContent =
        "03";

}


// ============================================================
// COMPLETED
// ============================================================

function handleCompletedCheckIn(
    attendee
) {

    stopPolling();

    displayAttendee(
        attendee
    );


    showStatus();

    progress.classList.remove(
        "hidden"
    );


    statusPanel.classList.remove(
        "error"
    );


    statusPanel.classList.add(
        "success"
    );


    setStep(3);


    progressFill.style.width =
        "100%";


    statusIcon.textContent =
        "✓";


    statusKicker.textContent =
        "CHECK-IN CONFIRMED";


    statusTitle.textContent =
        "You're officially checked in.";


    statusMessage.textContent =
        "Your conference badge is ready. Welcome to Solstice 2026.";


    resetButton.classList.remove(
        "hidden"
    );


    cardTitle.textContent =
        "Check-in complete";


    stepBadge.textContent =
        "03";

}


// ============================================================
// ERROR
// ============================================================

function showError(
    title,
    message
) {

    stopPolling();

    showStatus();


    progress.classList.add(
        "hidden"
    );


    statusPanel.classList.remove(
        "success"
    );


    statusPanel.classList.add(
        "error"
    );


    statusIcon.textContent =
        "×";


    statusKicker.textContent =
        "CHECK-IN ERROR";


    statusTitle.textContent =
        title;


    statusMessage.textContent =
        message;


    cardTitle.textContent =
        "Something went wrong";


    stepBadge.textContent =
        "01";


    resetButton.classList.remove(
        "hidden"
    );


    setLoading(false);

}


// ============================================================
// SHOW STATUS
// ============================================================

function showStatus() {

    statusPanel.classList.remove(
        "hidden"
    );

}


// ============================================================
// CLEAR STATUS
// ============================================================

function clearStatus() {

    statusPanel.classList.add(
        "hidden"
    );


    statusPanel.classList.remove(
        "success",
        "error"
    );


    progress.classList.add(
        "hidden"
    );


    attendeeBox.classList.add(
        "hidden"
    );


    resetButton.classList.add(
        "hidden"
    );


    progressFill.style.width =
        "20%";


    attendeeName.textContent =
        "—";


    jobId.textContent =
        "—";

}


// ============================================================
// LOADING
// ============================================================

function setLoading(
    isLoading
) {

    checkinButton.disabled =
        isLoading;


    qrInput.disabled =
        isLoading;


    if (isLoading) {

        checkinButton.textContent =
            "Checking…";

    } else {

        checkinButton.textContent =
            "Check in →";

    }

}


// ============================================================
// STEP
// ============================================================

function setStep(step) {

    stepBadge.textContent =
        String(step)
            .padStart(2, "0");


    if (step === 1) {

        cardTitle.textContent =
            "Enter your QR code";


        progressFill.style.width =
            "20%";

    }


    if (step === 2) {

        cardTitle.textContent =
            "Preparing your badge";


        progressFill.style.width =
            "65%";

    }


    if (step === 3) {

        cardTitle.textContent =
            "Check-in complete";


        progressFill.style.width =
            "100%";

    }

}


// ============================================================
// RESET
// ============================================================

resetButton.addEventListener(
    "click",
    () => {

        stopPolling();

        form.reset();

        registrationName.value =
            "";


        clearStatus();


        registrationForm.classList.add(
            "hidden"
        );


        registrationSuccess.classList.add(
            "hidden"
        );


        form.classList.remove(
            "hidden"
        );


        registerPrompt.classList.remove(
            "hidden"
        );


        cardTitle.textContent =
            "Enter your QR code";


        stepBadge.textContent =
            "01";


        setLoading(false);

        qrInput.disabled =
            false;


        qrInput.focus();

    }
);


// ============================================================
// STOP POLLING
// ============================================================

function stopPolling() {

    if (pollingTimer) {

        clearInterval(
            pollingTimer
        );

        pollingTimer = null;

    }

}


// ============================================================
// INITIAL PAGE STATE
// ============================================================

window.addEventListener(
    "DOMContentLoaded",
    () => {

        qrInput.focus();

    }
);