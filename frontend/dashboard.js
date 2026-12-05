// ============================================================
// VEGETABLE PHENOTYPING AI
// DASHBOARD JAVASCRIPT
// ============================================================


// ============================================================
// BACKEND CONFIGURATION
// ============================================================

const API_BASE_URL =
    ["localhost", "127.0.0.1"].includes(window.location.hostname) &&
    window.location.port === "5501"
        ? "http://127.0.0.1:5000"
        : window.location.origin;
let performanceChart = null;

let performanceHistory = {
    labels: [],
    inferenceTime: [],
    fps: []
};


// ============================================================
// CHECK LOGIN
// ============================================================

const loggedIn = localStorage.getItem("vpLoggedIn");

if (loggedIn !== "true") {

    window.location.href = "index.html";

}


// ============================================================
// LOAD CURRENT USER
// ============================================================

let currentUser = {

    name: "User",

    email: "user@email.com"

};


try {

    const savedUser =
        localStorage.getItem("vpCurrentUser");


    if (savedUser) {

        currentUser =
            JSON.parse(savedUser);

    }

}

catch (error) {

    console.error(
        "Could not load user information:",
        error
    );

}


const userName =
    currentUser.name || "User";


const userEmail =
    currentUser.email ||
    "user@email.com";


// ============================================================
// DISPLAY USER INFORMATION
// ============================================================

document.addEventListener(
    "DOMContentLoaded",
    function () {

        const userNameElement =
            document.getElementById("userName");


        const userEmailElement =
            document.getElementById("userEmail");


        const profileNameElement =
            document.getElementById("profileName");


        const profileEmailElement =
            document.getElementById("profileEmail");


        if (userNameElement) {

            userNameElement.textContent =
                userName;

        }


        if (userEmailElement) {

            userEmailElement.textContent =
                userEmail;

        }


        if (profileNameElement) {

            profileNameElement.textContent =
                userName;

        }


        if (profileEmailElement) {

            profileEmailElement.textContent =
                userEmail;

        }


        // ====================================================
        // USER AVATAR
        // ====================================================

        const firstLetter =
            userName
                .charAt(0)
                .toUpperCase();


        const userAvatar =
            document.getElementById(
                "userAvatar"
            );


        const profileAvatar =
            document.getElementById(
                "profileAvatar"
            );


        if (userAvatar) {

            userAvatar.textContent =
                firstLetter;

        }


        if (profileAvatar) {

            profileAvatar.textContent =
                firstLetter;

        }


        // ====================================================
        // LOAD SAVED DATA
        // ====================================================

        loadAnalysisCount();

        renderHistory();

        loadPreviousResult();

        checkBackendConnection();

    }
);


// ============================================================
// SECTION NAVIGATION
// ============================================================

function showSection(sectionId) {

    console.log(
        "Opening section:",
        sectionId
    );


    // --------------------------------------------------------
    // Hide all sections
    // --------------------------------------------------------

    const sections =
        document.querySelectorAll(
            ".content-section"
        );


    sections.forEach(
        function (section) {

            section.classList.remove(
                "active-section"
            );

        }
    );


    // --------------------------------------------------------
    // Show selected section
    // --------------------------------------------------------

    const selectedSection =
        document.getElementById(
            sectionId
        );


    if (selectedSection) {

        selectedSection.classList.add(
            "active-section"
        );

    }
    if (sectionId === "edge" && performanceChart) {


        requestAnimationFrame(() => {

            performanceChart.resize();
            performanceChart.update();

        });

    }


    // --------------------------------------------------------
    // Update navigation
    // --------------------------------------------------------

    const navItems =
        document.querySelectorAll(
            ".nav-item"
        );


    navItems.forEach(
        function (item) {

            item.classList.remove(
                "active"
            );

        }
    );


    navItems.forEach(
        function (item) {

            const onclickValue =
                item.getAttribute(
                    "onclick"
                );


            if (
                onclickValue &&
                onclickValue.includes(
                    "showSection('" +
                    sectionId +
                    "')"
                )
            ) {

                item.classList.add(
                    "active"
                );

            }

        }
    );


    // --------------------------------------------------------
    // Page title
    // --------------------------------------------------------

    const titles = {

        overview:
            "Dashboard Overview",

        analysis:
            "Vegetable Analysis",

        segmentation:
            "Semantic Segmentation",

        phenotyping:
            "Vegetable Phenotyping",

        explainable:
            "Explainable AI",

        edge:
            "Edge Performance",

        history:
            "Analysis History",

        profile:
            "Profile"

    };


    const pageTitle =
        document.getElementById(
            "pageTitle"
        );


    if (pageTitle) {

        pageTitle.textContent =
            titles[sectionId] ||
            "Dashboard";

    }

}


// ============================================================
// IMAGE PREVIEW
// ============================================================

function previewImage(event) {

    console.log(
        "Image selection started."
    );


    const file =
        event.target.files[0];


    if (!file) {

        return;

    }


    // --------------------------------------------------------
    // Validate image type
    // --------------------------------------------------------

    const allowedTypes = [

        "image/jpeg",

        "image/jpg",

        "image/png",

        "image/webp",

        "image/bmp"

    ];


    if (
        !allowedTypes.includes(
            file.type
        )
    ) {

        alert(
            "Please select a valid image: JPG, JPEG, PNG, WEBP or BMP."
        );


        event.target.value =
            "";


        return;

    }


    // --------------------------------------------------------
    // Get HTML elements
    // --------------------------------------------------------

    const preview =
        document.getElementById(
            "previewImage"
        );


    const emptyPreview =
        document.getElementById(
            "emptyPreview"
        );


    const fileName =
        document.getElementById(
            "fileName"
        );


    const previewStatus =
        document.getElementById(
            "previewStatus"
        );


    const analyzeBtn =
        document.getElementById(
            "analyzeBtn"
        );


    // --------------------------------------------------------
    // Create temporary preview
    // --------------------------------------------------------

    const imageURL =
        URL.createObjectURL(
            file
        );


    if (preview) {

        preview.src =
            imageURL;

        preview.style.display =
            "block";

    }


    if (emptyPreview) {

        emptyPreview.style.display =
            "none";

    }


    // --------------------------------------------------------
    // Display file name
    // --------------------------------------------------------

    if (fileName) {

        fileName.textContent =
            file.name;

    }


    // --------------------------------------------------------
    // Update status
    // --------------------------------------------------------

    if (previewStatus) {

        previewStatus.textContent =
            "Image Ready";

        previewStatus.style.color =
            "#16a34a";

    }


    // --------------------------------------------------------
    // Enable analyze button
    // --------------------------------------------------------

    if (analyzeBtn) {

        analyzeBtn.disabled =
            false;

        analyzeBtn.textContent =
            "Analyze Image";

    }


    // --------------------------------------------------------
    // Save last image name
    // --------------------------------------------------------

    localStorage.setItem(
        "vpLastImage",
        file.name
    );


    console.log(
        "Selected image:",
        file.name
    );

}


// ============================================================
// START REAL AI ANALYSIS
// ============================================================

async function startAnalysis() {

    console.log(
        "========================================"
    );


    console.log(
        "STARTING REAL AI ANALYSIS"
    );


    console.log(
        "========================================"
    );


    // --------------------------------------------------------
    // Get image input
    // --------------------------------------------------------

    const fileInput =
        document.getElementById(
            "imageInput"
        );


    const analyzeBtn =
        document.getElementById(
            "analyzeBtn"
        );


    if (!fileInput) {

        alert(
            "Image input was not found."
        );


        return;

    }


    const file =
        fileInput.files[0];


    if (!file) {

        alert(
            "Please select an image first."
        );


        return;

    }


    // --------------------------------------------------------
    // Disable button while processing
    // --------------------------------------------------------

    if (analyzeBtn) {

        analyzeBtn.disabled =
            true;

        analyzeBtn.textContent =
            "Analyzing...";

    }


    // --------------------------------------------------------
    // Update status
    // --------------------------------------------------------

    const previewStatus =
        document.getElementById(
            "previewStatus"
        );


    if (previewStatus) {

        previewStatus.textContent =
            "AI Processing...";

        previewStatus.style.color =
            "#2563eb";

    }


    try {


        // ====================================================
        // CREATE FORM DATA
        // ====================================================

        const formData =
            new FormData();


        formData.append(
            "image",
            file
        );


        console.log(
            "Selected file:",
            file.name
        );


        console.log(
            "File type:",
            file.type
        );


        console.log(
            "File size:",
            file.size,
            "bytes"
        );


        console.log(
            "Sending request to:",
            API_BASE_URL +
            "/predict"
        );


        // ====================================================
        // SEND IMAGE TO FLASK
        // ====================================================

        const response =
            await fetch(

                API_BASE_URL +
                "/predict",

                {

                    method:
                        "POST",

                    body:
                        formData

                }

            );


        console.log(
            "Backend response status:",
            response.status
        );


        // ====================================================
        // READ JSON RESPONSE
        // ====================================================

        const data =
            await response.json();


        console.log(
            "Complete backend response:"
        );


        console.log(
            data
        );


        // ====================================================
        // CHECK RESPONSE
        // ====================================================

        if (
            !response.ok ||
            !data.success
        ) {

            throw new Error(

                data.error ||
                "AI analysis failed."

            );

        }


        // ====================================================
        // GET MODEL RESULT
        // ====================================================

        const result =
            data.result;


        console.log(
            "========================================"
        );


        console.log(
            "MODEL INFERENCE COMPLETED"
        );


        console.log(
            "Prediction:",
            result.prediction
        );


        console.log(
            "Confidence:",
            result.confidence
        );


        console.log(
            "Phenotyping:",
            result.phenotyping
        );


        console.log(
            "Segmentation:",
            result.segmentation
        );


        console.log(
            "Edge Performance:",
            result.edge_performance
        );


        console.log(
            "Original Image:",
            result.original_image
        );


        console.log(
            "========================================"
        );


        // ====================================================
        // DISPLAY RESULTS
        // ====================================================

        displayAnalysisResults(

            result,

            file

        );

        updatePerformanceChart(result.edge_performance);
        // ====================================================
        // SAVE LAST RESULT
        // ====================================================

        localStorage.setItem(

            "vpLastResult",

            JSON.stringify(
                result
            )

        );


        // ====================================================
        // UPDATE ANALYSIS COUNT
        // ====================================================

        let count =
            parseInt(

                localStorage.getItem(
                    "vpAnalysisCount"
                ) || "0"

            );


        count++;


        localStorage.setItem(

            "vpAnalysisCount",

            count

        );


        const totalAnalyses =
            document.getElementById(
                "totalAnalyses"
            );


        if (totalAnalyses) {

            totalAnalyses.textContent =
                count;

        }


        // ====================================================
        // SAVE HISTORY
        // ====================================================

        saveAnalysisHistory(

            result,

            file.name

        );


        // ====================================================
        // UPDATE STATUS
        // ====================================================

        if (previewStatus) {

            previewStatus.textContent =
                "Analysis Complete";

            previewStatus.style.color =
                "#16a34a";

        }


        // ====================================================
        // OPEN SEGMENTATION
        // ====================================================

        showSection(
            "segmentation"
        );


        console.log(
            "Results displayed successfully."
        );

    }


    catch (error) {


        console.error(
            "========================================"
        );


        console.error(
            "AI ANALYSIS ERROR"
        );


        console.error(
            error
        );


        console.error(
            "========================================"
        );


        // ----------------------------------------------------
        // Update status
        // ----------------------------------------------------

        if (previewStatus) {

            previewStatus.textContent =
                "Analysis Failed";

            previewStatus.style.color =
                "#dc2626";

        }


        // ----------------------------------------------------
        // Error message
        // ----------------------------------------------------

        let errorMessage =
            error.message;


        if (
            error.message.includes(
                "Failed to fetch"
            )
        ) {

            errorMessage =

                "Could not connect to the AI backend.\n\n" +

                "Please make sure Flask is running at:\n" +

                "http://127.0.0.1:5000";

        }


        alert(

            "AI analysis failed.\n\n" +

            errorMessage

        );

    }


    finally {


        // ----------------------------------------------------
        // Enable button again
        // ----------------------------------------------------

        if (analyzeBtn) {

            analyzeBtn.disabled =
                false;

            analyzeBtn.textContent =
                "Analyze Image";

        }

    }

}


// ============================================================
// DISPLAY ANALYSIS RESULTS
// ============================================================

function displayAnalysisResults(
    result,
    file
) {

    console.log(
        "Displaying AI results..."
    );


    // TINY-CAM EXPLAINABILITY
    const explainability = result.explainability;

    console.log(
        "Tiny-CAM data:",
        explainability
    );

    const tinyCamImage =
        document.getElementById("tinyCamImage");

    const tinyCamPlaceholder =
        document.getElementById("tinyCamPlaceholder");

    if (
        tinyCamImage &&
        explainability &&
        explainability.heatmap
    ) {
        const tinyCamURL =
        API_BASE_URL +
        explainability.heatmap +
        "?t=" + Date.now();

        console.log("Loading Tiny-CAM:", tinyCamURL);

        tinyCamImage.onload = function () {

            tinyCamImage.style.display = "block";

        if (tinyCamPlaceholder) {
            tinyCamPlaceholder.style.display = "none";
        }

        console.log("Tiny-CAM loaded successfully.");
    };

    tinyCamImage.onerror = function () {
        console.error("Tiny-CAM image could not be loaded.");
        tinyCamImage.style.display = "none";

        if (tinyCamPlaceholder) {
            tinyCamPlaceholder.style.display = "block";
        }
    };

    tinyCamImage.src = tinyCamURL;

    }
    else {
        console.warn("Tiny-CAM data or image element is missing.");

        if (tinyCamImage) {
            tinyCamImage.style.display = "none";
        }

        if (tinyCamPlaceholder) {
            tinyCamPlaceholder.style.display = "block";
        }
    }



    // ========================================================
    // PREDICTED VEGETABLE
    // ========================================================

    const prediction =
        document.getElementById(
            "predictionResult"
        );


    if (prediction) {

        prediction.textContent =

            result.prediction ||

            "--";

    }


    // ========================================================
    // CONFIDENCE
    // ========================================================

    const confidence =
        document.getElementById(
            "confidenceResult"
        );


    if (confidence) {

        const confidenceValue =
            Number(
                result.confidence
            );


        if (
            Number.isFinite(
                confidenceValue
            )
        ) {

            confidence.textContent =

                confidenceValue.toFixed(2) +

                " %";

        }

        else {

            confidence.textContent =
                "-- %";

        }

    }


    // ========================================================
    // PHENOTYPING
    // ========================================================

    if (
        result.phenotyping
    ) {


        // ----------------------------------------------------
        // VEGETABLE AREA
        // ----------------------------------------------------

        const area =
            document.getElementById(
                "vegetableAreaResult"
            );


        if (area) {

            const areaValue =
                Number(
                    result.phenotyping
                        .vegetable_area
                );


            if (
                Number.isFinite(
                    areaValue
                )
            ) {

                area.textContent =

                    areaValue.toFixed(2) +

                    " %";

            }

            else {

                area.textContent =
                    "--";

            }

        }


        // ----------------------------------------------------
        // WIDTH
        // ----------------------------------------------------

        const width =
            document.getElementById(
                "widthResult"
            );


        if (width) {

            width.textContent =

                result.phenotyping.width +

                " px";

        }


        // ----------------------------------------------------
        // HEIGHT
        // ----------------------------------------------------

        const height =
            document.getElementById(
                "heightResult"
            );


        if (height) {

            height.textContent =

                result.phenotyping.height +

                " px";

        }


        // ----------------------------------------------------
        // SHAPE RATIO
        // ----------------------------------------------------

        const ratio =
            document.getElementById(
                "shapeRatioResult"
            );


        if (ratio) {

            ratio.textContent =

                result.phenotyping.shape_ratio;

        }

    }


    // ========================================================
    // EDGE PERFORMANCE
    // ========================================================

    if (
        result.edge_performance
    ) {


        // ----------------------------------------------------
        // INFERENCE TIME
        // ----------------------------------------------------

        const inferenceTime =
            document.getElementById(
                "inferenceTimeResult"
            );


        if (inferenceTime) {

            const time =
                Number(

                    result.edge_performance
                        .inference_time

                );


            if (
                Number.isFinite(time)
            ) {

                inferenceTime.textContent =

                    (

                        time * 1000

                    ).toFixed(2) +

                    " ms";

            }

            else {

                inferenceTime.textContent =
                    "-- ms";

            }

        }


        // ----------------------------------------------------
        // FPS
        // ----------------------------------------------------

        const fps =
            document.getElementById(
                "fpsResult"
            );


        if (fps) {

            const fpsValue =
                Number(

                    result.edge_performance
                        .fps

                );


            if (
                Number.isFinite(
                    fpsValue
                )
            ) {

                fps.textContent =

                    fpsValue.toFixed(2);

            }

            else {

                fps.textContent =
                    "--";

            }

        }


        // ----------------------------------------------------
        // DEVICE
        // ----------------------------------------------------

        const device =
            document.getElementById(
                "deviceResult"
            );


        if (device) {

            device.textContent =

                result.edge_performance
                    .device ||

                "--";

        }

    }


    // ========================================================
    // ORIGINAL IMAGE
    // ========================================================

    const originalImage =
        document.getElementById(
            "originalResultImage"
        );


    const originalPlaceholder =
        document.getElementById(
            "originalPlaceholder"
        );


    if (
        originalImage &&
        result.original_image
    ) {


        const originalURL =

            API_BASE_URL +

            result.original_image;


        console.log(
            "Loading original image:",
            originalURL
        );


        originalImage.src =
            originalURL;


        originalImage.style.display =
            "block";


        if (
            originalPlaceholder
        ) {

            originalPlaceholder.style.display =
                "none";

        }

    }


    // ========================================================
    // FALLBACK ORIGINAL IMAGE
    // ========================================================

    else if (
        originalImage &&
        file
    ) {


        const temporaryURL =
            URL.createObjectURL(
                file
            );


        originalImage.src =
            temporaryURL;


        originalImage.style.display =
            "block";


        if (
            originalPlaceholder
        ) {

            originalPlaceholder.style.display =
                "none";

        }

    }


    // ========================================================
    // SEGMENTATION MASK
    // ========================================================

    const mask =
        document.getElementById(
            "segmentationMask"
        );


    const maskPlaceholder =
        document.getElementById(
            "maskPlaceholder"
        );


    if (
        mask &&
        result.segmentation &&
        result.segmentation.mask
    ) {


        const maskURL =

            API_BASE_URL +

            result.segmentation.mask;


        console.log(
            "Loading segmentation mask:",
            maskURL
        );


        mask.src =
            maskURL;


        mask.style.display =
            "block";


        if (
            maskPlaceholder
        ) {

            maskPlaceholder.style.display =
                "none";

        }


        // ----------------------------------------------------
        // MASK LOAD SUCCESS
        // ----------------------------------------------------

        mask.onload =
            function () {

                console.log(
                    "Segmentation mask loaded successfully."
                );

            };


        // ----------------------------------------------------
        // MASK LOAD ERROR
        // ----------------------------------------------------

        mask.onerror =
            function () {

                console.error(
                    "Segmentation mask could not be loaded."
                );

            };
        }


    // ========================================================
    // SEGMENTATION OVERLAY
    // ========================================================

    const overlay =
        document.getElementById(
            "segmentationOverlay"
        );


    const overlayPlaceholder =
        document.getElementById(
            "overlayPlaceholder"
        );


    if (
        overlay &&
        result.segmentation &&
        result.segmentation.overlay
    ) {


        const overlayURL =

            API_BASE_URL +

            result.segmentation.overlay;


        console.log(
            "Loading segmentation overlay:",
            overlayURL
        );


        overlay.src =
            overlayURL;


        overlay.style.display =
            "block";


        if (
            overlayPlaceholder
        ) {

            overlayPlaceholder.style.display =
                "none";

        }

    }

  


    // ========================================================
    // MODEL SIZE
    // ========================================================

    const modelSize =
        document.getElementById(
            "modelSizeResult"
        );


    if (modelSize) {

        modelSize.textContent =
            "~0.09 MB";

    }


    console.log(
        "All available AI results displayed."
    );

    }





// ============================================================
// SAVE ANALYSIS HISTORY
// ============================================================

function saveAnalysisHistory(
    result,
    fileName
) {


    let history = [];


    try {

        history =
            JSON.parse(

                localStorage.getItem(
                    "vpHistory"
                ) || "[]"

            );

    }

    catch (error) {

        console.error(
            "Could not read history:",
            error
        );

        history = [];

    }


    // --------------------------------------------------------
    // Add newest analysis
    // --------------------------------------------------------

    history.unshift({

        fileName:
            fileName,

        prediction:
            result.prediction ||
            "--",

        confidence:
            result.confidence ||
            0,

        date:
            new Date().toLocaleString(),

        status:
            "Completed",

        originalImage:
            result.original_image ||
            "",

        mask:
            result.segmentation
                ? result.segmentation.mask
                : ""

    });


    // --------------------------------------------------------
    // Keep latest 20
    // --------------------------------------------------------

    if (
        history.length > 20
    ) {

        history =
            history.slice(
                0,
                20
            );

    }


    localStorage.setItem(

        "vpHistory",

        JSON.stringify(
            history
        )

    );


    renderHistory();

}


// ============================================================
// RENDER HISTORY TABLE
// ============================================================

function renderHistory() {

    const table =
        document.getElementById(
            "historyTable"
        );


    if (!table) {

        return;

    }


    let history = [];


    try {

        history =
            JSON.parse(

                localStorage.getItem(
                    "vpHistory"
                ) || "[]"

            );

    }

    catch (error) {

        console.error(
            "Could not load history:",
            error
        );

        history = [];

    }


    // --------------------------------------------------------
    // No history
    // --------------------------------------------------------

    if (
        history.length === 0
    ) {

        table.innerHTML = `

            <tr>

                <td colspan="5">

                    No analysis performed yet.

                </td>

            </tr>

        `;


        return;

    }


    // --------------------------------------------------------
    // Clear table
    // --------------------------------------------------------

    table.innerHTML =
        "";


    // --------------------------------------------------------
    // Create history rows
    // --------------------------------------------------------

    history.forEach(

        function (
            item,
            index
        ) {


            const row =
                document.createElement(
                    "tr"
                );


            const confidence =
                Number(
                    item.confidence
                );


            const safeFileName =
                escapeHTML(
                    item.fileName
                );


            const safeDate =
                escapeHTML(
                    item.date
                );


            const safePrediction =
                escapeHTML(
                    item.prediction
                );


            row.innerHTML = `

                <td>
                    ${index + 1}
                </td>

                <td>
                    ${safeFileName}
                </td>

                <td>
                    ${safeDate}
                </td>

                <td>

                    <span class="status-completed">

                        Completed

                    </span>

                </td>

                <td>

                    ${safePrediction}

                    ${
                        Number.isFinite(
                            confidence
                        )
                        ? "(" +
                          confidence.toFixed(2) +
                          "%)"
                        : ""
                    }

                </td>

            `;


            table.appendChild(
                row
            );

        }

    );

}


// ============================================================
// ESCAPE HTML
// ============================================================

function escapeHTML(value) {

    if (
        value === null ||
        value === undefined
    ) {

        return "";

    }


    const element =
        document.createElement(
            "div"
        );


    element.textContent =
        String(value);


    return element.innerHTML;

}


// ============================================================
// LOAD PREVIOUS RESULT
// ============================================================

function loadPreviousResult() {

    const savedResult =
        localStorage.getItem(
            "vpLastResult"
        );


    if (!savedResult) {

        console.log(
            "No previous result found."
        );


        return;

    }


    try {


        const result =
            JSON.parse(
                savedResult
            );


        console.log(
            "Previous result loaded:",
            result
        );


        displayAnalysisResults(

            result,

            null

        );

    }


    catch (error) {

        console.error(

            "Could not load previous result:",

            error

        );

    }

}


// ============================================================
// LOAD ANALYSIS COUNT
// ============================================================

function loadAnalysisCount() {

    const count =
        localStorage.getItem(
            "vpAnalysisCount"
        ) || "0";


    const totalAnalyses =
        document.getElementById(
            "totalAnalyses"
        );


    if (totalAnalyses) {

        totalAnalyses.textContent =
            count;

    }

}


// ============================================================
// CHECK BACKEND CONNECTION
// ============================================================

async function checkBackendConnection() {

    console.log(
        "Checking AI backend connection..."
    );


    try {


        const response =
            await fetch(

                API_BASE_URL +
                "/health"

            );


        if (!response.ok) {

            throw new Error(
                "Backend health check failed."
            );

        }


        const data =
            await response.json();


        console.log(
            "Backend health:",
            data
        );


        if (
            data.status ===
            "healthy"
        ) {

            console.log(
                "AI backend is ONLINE."
            );


            return true;

        }

    }


    catch (error) {

        console.error(

            "AI backend is OFFLINE:",

            error

        );


        return false;

    }


    return false;

}


// ============================================================
// LOGOUT
// ============================================================

function logout() {

    console.log(
        "Logging out..."
    );


    localStorage.removeItem(
        "vpLoggedIn"
    );


    localStorage.removeItem(
        "vpCurrentUser"
    );


    window.location.href =
        "index.html";

}
function updatePerformanceChart(edgeData) {

    if (!edgeData) return;

    const timeMs = Number(edgeData.inference_time) * 1000;
    const fps = Number(edgeData.fps);

    if (!Number.isFinite(timeMs) || !Number.isFinite(fps)) {
        return;
    }

    const canvas = document.getElementById("performanceChart");

    const placeholder = document.getElementById(
        "performancePlaceholder"
    );

    const container = document.getElementById(
        "performanceChartContainer"
    );

    if (!canvas || !container) return;

    if (typeof Chart === "undefined") {
        console.error("Chart.js is not loaded.");
        return;
    }

    // Record actual inference measurements
    performanceHistory.labels.push(
        new Date().toLocaleTimeString()
    );

    performanceHistory.inferenceTime.push(timeMs);
    performanceHistory.fps.push(fps);

    // Keep the latest 20 predictions
    if (performanceHistory.labels.length > 20) {

        performanceHistory.labels.shift();
        performanceHistory.inferenceTime.shift();
        performanceHistory.fps.shift();

    }

    // Hide placeholder
    if (placeholder) {
        placeholder.style.display = "none";
    }

    container.style.display = "block";

    // Update existing chart
    if (performanceChart) {

        performanceChart.update();

        return;
    }

    // Create new chart
    performanceChart = new Chart(canvas, {

        type: "line",

        data: {

            labels: performanceHistory.labels,

            datasets: [

                {
                    label: "Inference Time (ms)",
                    data: performanceHistory.inferenceTime,
                    borderColor: "#16a34a",
                    backgroundColor: "rgba(22,163,74,0.10)",
                    borderWidth: 3,
                    pointRadius: 5,
                    pointHoverRadius: 7,
                    tension: 0.3,
                    fill: true,
                    yAxisID: "y"
                },

                {
                    label: "FPS",
                    data: performanceHistory.fps,
                    borderColor: "#2563eb",
                    backgroundColor: "rgba(37,99,235,0.10)",
                    borderWidth: 3,
                    pointRadius: 5,
                    pointHoverRadius: 7,
                    tension: 0.3,
                    fill: false,
                    yAxisID: "y1"
                }

            ]

        },

        options: {

            responsive: true,
            maintainAspectRatio: false,

            interaction: {
                mode: "index",
                intersect: false
            },

            plugins: {

                legend: {
                    position: "top"
                },

                tooltip: {
                    enabled: true
                }

            },

            scales: {

                x: {
                    title: {
                        display: true,
                        text: "Prediction Time"
                    }
                },

                y: {
                    type: "linear",
                    position: "left",
                    beginAtZero: true,

                    title: {
                        display: true,
                        text: "Inference Time (ms)"
                    }
                },

                y1: {
                    type: "linear",
                    position: "right",
                    beginAtZero: true,

                    title: {
                        display: true,
                        text: "Frames Per Second"
                    },

                    grid: {
                        drawOnChartArea: false
                    }
                }

            }

        }

    });

}

// ============================================================
// END OF DASHBOARD JAVASCRIPT
// ============================================================