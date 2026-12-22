document.addEventListener("DOMContentLoaded", function () {

    const uploadArea = document.getElementById("uploadArea");
    const imageInput = document.getElementById("imageInput");
    const imagePreview = document.getElementById("imagePreview");
    const uploadPlaceholder = document.getElementById("uploadPlaceholder");
    const fileName = document.getElementById("fileName");
    const analyzeButton = document.getElementById("analyzeButton");
    const resetButton = document.getElementById("resetButton");
    const uploadMessage = document.getElementById("uploadMessage");

    if (!uploadArea || !imageInput || !analyzeButton) {
        return;
    }

    let selectedFile = null;
    let previewUrl = null;
    let isAnalyzing = false;

    uploadArea.addEventListener("click", function (event) {

        if (event.target !== imageInput && !isAnalyzing) {
            imageInput.click();
        }

    });

    imageInput.addEventListener("change", function () {

        if (imageInput.files.length > 0) {
            selectImage(imageInput.files[0]);
        }

    });

    uploadArea.addEventListener("dragover", function (event) {

        event.preventDefault();

        if (!isAnalyzing) {
            uploadArea.classList.add("drag-active");
        }

    });

    uploadArea.addEventListener("dragleave", function () {

        uploadArea.classList.remove("drag-active");

    });

    uploadArea.addEventListener("drop", function (event) {

        event.preventDefault();

        uploadArea.classList.remove("drag-active");

        if (!isAnalyzing && event.dataTransfer.files.length > 0) {
            selectImage(event.dataTransfer.files[0]);
        }

    });

    async function preparePhoto(file) {
        if (file.size <= 4000000) return file;
        const image = new Image();
        image.src = previewUrl;
        await image.decode();
        const ratio = Math.min(1, 1800/Math.max(image.naturalWidth,image.naturalHeight));
        const canvas = document.createElement("canvas");
        canvas.width = Math.max(1,Math.round(image.naturalWidth*ratio));
        canvas.height = Math.max(1,Math.round(image.naturalHeight*ratio));
        canvas.getContext("2d").drawImage(image,0,0,canvas.width,canvas.height);
        for (const quality of [0.88,0.72,0.55]) {
            const blob = await new Promise(resolve => canvas.toBlob(resolve,"image/jpeg",quality));
            if (blob && blob.size<=4000000) return new File([blob],"photo.jpg",{type:"image/jpeg"});
        }
        throw Error("Please choose a smaller photo.");
    }

    function selectImage(file) {

        if (isAnalyzing) {
            return;
        }

        const allowedTypes = [
            "image/jpeg",
            "image/png",
            "image/webp"
        ];

        if (!allowedTypes.includes(file.type)) {

            showMessage(
                "Please select a JPG, PNG or WEBP image.",
                "error"
            );

            return;

        }

        if (file.size > 10 * 1024 * 1024) {

            showMessage(
                "Image size must be less than 10 MB.",
                "error"
            );

            return;

        }

        selectedFile = file;

        if (previewUrl) {
            URL.revokeObjectURL(previewUrl);
        }

        previewUrl = URL.createObjectURL(file);

        imagePreview.src = previewUrl;
        imagePreview.hidden = false;

        uploadPlaceholder.hidden = true;

        fileName.textContent = file.name;

        analyzeButton.disabled = false;

        clearResults();

        showMessage("", "");

    }

    analyzeButton.addEventListener("click", async function () {

        if (!selectedFile || isAnalyzing) {
            return;
        }

        isAnalyzing = true;

        analyzeButton.disabled = true;
        resetButton.disabled = true;
        imageInput.disabled = true;

        analyzeButton.textContent = "Analyzing Plant...";

        clearResults();

        showMessage(
            "AI model is analyzing your leaf image and generating Grad-CAM visualizations...",
            "info"
        );

        const formData = new FormData();

        try {
            const prepared = await preparePhoto(selectedFile);
            formData.append("image", prepared);

            const response = await fetch("/api/upload", {
                method: "POST",
                body: formData
            });

            if (response.status === 413) throw Error("The upload is too large. Choose a smaller photo.");
            if (!response.headers.get("content-type")?.includes("application/json")) {
                throw Error("The server is unavailable. Please retry in a moment.");
            }
            const data = await response.json();
            const warning = window.recordUpload(data);

            if (!response.ok || data.success === false) {

                throw new Error(
                    [data.error || data.message || "Plant analysis failed.",warning].filter(Boolean).join(" ")
                );

            }

            const result = {
                ...data,
                ...(data.result || {}),
                ...(data.prediction || {})
            };

            if (!result.plant_name || !result.disease_name) {

                throw new Error(
                    "The API did not return a complete prediction."
                );

            }

            displayResults(result);

            displayGradCAM(
                result.gradcam || data.gradcam,
                result.class_name
            );

            showMessage(
                warning || "Plant analysis completed successfully.",
                warning ? "error" : "success"
            );

        } catch (error) {

            console.error(error);

            showMessage(
                error.message || "Unable to analyze the image.",
                "error"
            );

        } finally {

            isAnalyzing = false;

            analyzeButton.disabled = false;
            resetButton.disabled = false;
            imageInput.disabled = false;

            analyzeButton.textContent = "Analyze Plant";

        }

    });

    function displayResults(result) {

        document.getElementById("emptyResult").hidden = true;

        document.getElementById("resultContent").hidden = false;

        document.getElementById("plantName").textContent =
            formatName(result.plant_name);

        document.getElementById("diseaseName").textContent =
            formatName(result.disease_name);

        const confidence = Number(result.confidence);

        if (Number.isFinite(confidence)) {

            document.getElementById("confidenceScore").textContent =
                confidence.toFixed(2) + "%";

            document.getElementById("confidenceBar").style.width =
                Math.max(0, Math.min(100, confidence)) + "%";

        } else {

            document.getElementById("confidenceScore").textContent =
                "Unavailable";

        }

        const status = document.getElementById("resultStatus");

        const isHealthy =
            result.is_healthy === true ||
            String(result.disease_name).toLowerCase() === "healthy";

        if (isHealthy) {

            status.textContent = "✓ Healthy Plant";

            status.style.background = "#dcfce7";
            status.style.color = "#166534";

        } else {

            status.textContent = "⚠ Possible Disease Detected";

            status.style.background = "#fee2e2";
            status.style.color = "#991b1b";

        }

        document.getElementById("symptomsText").textContent =
            result.symptoms || "Information unavailable.";

        document.getElementById("treatmentText").textContent =
            result.treatment || "Information unavailable.";

        document.getElementById("preventionText").textContent =
            result.prevention || "Information unavailable.";

        const topContainer =
            document.getElementById("topPredictions");

        topContainer.replaceChildren();

        if (
            Array.isArray(result.top_predictions) &&
            result.top_predictions.length > 0
        ) {

            document.getElementById("alternativeResults").hidden = false;

            result.top_predictions.forEach(function (prediction) {

                const row = document.createElement("div");

                row.className = "result-row";

                const name = document.createElement("span");

                name.textContent = formatName(
                    prediction.class_name || "Unknown"
                );

                const score = document.createElement("strong");

                const value = Number(prediction.confidence);

                score.textContent = Number.isFinite(value)
                    ? value.toFixed(2) + "%"
                    : "Unavailable";

                row.appendChild(name);
                row.appendChild(score);

                topContainer.appendChild(row);

            });

        }

        const disclaimer =
            document.getElementById("predictionDisclaimer");

        if (disclaimer && result.disclaimer) {

            disclaimer.textContent = result.disclaimer;

        }

    }

    function displayGradCAM(gradcam, predictedClass) {

        const section =
            document.getElementById("gradcamSection");

        const status =
            document.getElementById("gradcamStatus");

        const images =
            document.getElementById("gradcamImages");

        const legend =
            document.getElementById("gradcamLegend");

        const details =
            document.getElementById("gradcamDetails");

        const message =
            document.getElementById("gradcamMessage");

        if (!section) {
            return;
        }

        section.hidden = false;

        if (
            !gradcam ||
            !gradcam.original_url ||
            !gradcam.heatmap_url ||
            !gradcam.overlay_url
        ) {

            status.textContent = "Unavailable";

            status.className =
                "gradcam-badge gradcam-unavailable";

            images.hidden = true;
            legend.hidden = true;
            details.hidden = true;

            message.textContent =
                "Grad-CAM visualization could not be generated. Your plant prediction is still available.";

            return;

        }

        if (
            predictedClass &&
            gradcam.class_name !== predictedClass
        ) {

            status.textContent = "Class Mismatch";

            status.className =
                "gradcam-badge gradcam-unavailable";

            images.hidden = true;
            legend.hidden = true;
            details.hidden = true;

            message.textContent =
                "The explanation does not match the predicted class, so the visualization has been hidden.";

            return;

        }

        const original =
            document.getElementById("gradcamOriginal");

        const heatmap =
            document.getElementById("gradcamHeatmap");

        const overlay =
            document.getElementById("gradcamOverlay");

        status.textContent = "Visualization Generated";

        status.className =
            "gradcam-badge gradcam-success";

        function handleImageError() {

            status.textContent = "Image Loading Failed";

            status.className =
                "gradcam-badge gradcam-unavailable";

            images.hidden = true;
            legend.hidden = true;

            message.textContent =
                "One or more visualization images could not be loaded. The prediction remains available.";

        }

        original.onerror = handleImageError;
        heatmap.onerror = handleImageError;
        overlay.onerror = handleImageError;

        original.src = gradcam.original_url;

        heatmap.src = gradcam.heatmap_url;

        overlay.src = gradcam.overlay_url;

        images.hidden = false;
        legend.hidden = false;
        details.hidden = false;

        document.getElementById("gradcamClass").textContent =
            formatName(gradcam.class_name);

        const confidence = Number(gradcam.confidence);

        document.getElementById("gradcamConfidence").textContent =
            Number.isFinite(confidence)
                ? confidence.toFixed(2) + "%"
                : "Unavailable";

        const featureShape = gradcam.feature_map_shape;

        if (Array.isArray(featureShape)) {

            const dimensions = featureShape.length === 4
                ? featureShape.slice(1)
                : featureShape;

            document.getElementById("gradcamFeatureShape").textContent =
                dimensions.join(" × ");

        } else {

            document.getElementById("gradcamFeatureShape").textContent =
                "Unavailable";

        }

        if (gradcam.has_positive_activation === false) {

            status.textContent = "No Positive Activation";

            status.className =
                "gradcam-badge gradcam-unavailable";

            legend.hidden = true;

            message.textContent =
                "No positive activation was detected for this prediction. The heatmap may not provide a meaningful explanation.";

        } else {

            message.textContent =
                "Warmer colors represent stronger positive contributions to the predicted class, while cooler colors represent weaker contributions. Highlighted regions do not necessarily represent exact diseased areas.";

        }

    }

    function clearGradCAM() {

        const section =
            document.getElementById("gradcamSection");

        if (!section) {
            return;
        }

        section.hidden = true;

        document.getElementById("gradcamImages").hidden = true;

        document.getElementById("gradcamLegend").hidden = true;

        document.getElementById("gradcamDetails").hidden = true;

        const imageIds = [
            "gradcamOriginal",
            "gradcamHeatmap",
            "gradcamOverlay"
        ];

        imageIds.forEach(function (id) {

            const image = document.getElementById(id);

            if (image) {

                image.onerror = null;

                image.removeAttribute("src");

            }

        });

        const status =
            document.getElementById("gradcamStatus");

        status.textContent = "Awaiting Analysis";

        status.className = "gradcam-badge";

        document.getElementById("gradcamClass").textContent = "—";

        document.getElementById("gradcamConfidence").textContent = "—";

        document.getElementById("gradcamFeatureShape").textContent = "—";

        document.getElementById("gradcamMessage").textContent =
            "Complete a plant analysis to generate Grad-CAM visualizations.";

    }

    function formatName(value) {

        return String(value || "Unknown")
            .replace(/___/g, " — ")
            .replace(/_/g, " ")
            .replace(/\b\w/g, function (letter) {

                return letter.toUpperCase();

            });

    }

    function clearResults() {

        document.getElementById("emptyResult").hidden = false;

        document.getElementById("resultContent").hidden = true;

        document.getElementById("alternativeResults").hidden = true;

        document.getElementById("plantName").textContent = "—";

        document.getElementById("diseaseName").textContent = "—";

        document.getElementById("confidenceScore").textContent = "—";

        document.getElementById("confidenceBar").style.width = "0%";

        document.getElementById("topPredictions").replaceChildren();

        document.getElementById("symptomsText").textContent =
            "Complete an analysis to view symptoms.";

        document.getElementById("treatmentText").textContent =
            "Complete an analysis to view treatment.";

        document.getElementById("preventionText").textContent =
            "Complete an analysis to view prevention measures.";

        clearGradCAM();

    }

    resetButton.addEventListener("click", function () {

        if (isAnalyzing) {
            return;
        }

        selectedFile = null;

        if (previewUrl) {

            URL.revokeObjectURL(previewUrl);

            previewUrl = null;

        }

        imageInput.value = "";

        imagePreview.removeAttribute("src");

        imagePreview.hidden = true;

        uploadPlaceholder.hidden = false;

        fileName.textContent = "";

        analyzeButton.disabled = true;

        clearResults();

        showMessage("", "");

    });

    function showMessage(message, type) {

        uploadMessage.textContent = message;

        uploadMessage.className = "message " + type;

    }

});