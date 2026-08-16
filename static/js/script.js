document.addEventListener("DOMContentLoaded", () => {
    const fileInput = document.getElementById("image");
    const uploadArea = document.getElementById("uploadArea");
    const uploadForm = document.getElementById("uploadForm");
    const previewContainer = document.getElementById("previewContainer");
    const imagePreview = document.getElementById("imagePreview");
    const fileName = document.getElementById("fileName");
    const removeImage = document.getElementById("removeImage");
    const predictButton = document.getElementById("predictButton");

    if (!fileInput) return;


    // ---------------------------------------------------------
    // File Selection
    // ---------------------------------------------------------

    fileInput.addEventListener("change", () => {
        if (fileInput.files.length > 0) {
            showPreview(fileInput.files[0]);
        }
    });


    // ---------------------------------------------------------
    // Show Image Preview
    // ---------------------------------------------------------

    function showPreview(file) {

        if (!file.type.startsWith("image/")) {
            alert("Please select a valid image file.");
            fileInput.value = "";
            return;
        }

        const reader = new FileReader();

        reader.onload = (event) => {
            imagePreview.src = event.target.result;
            fileName.textContent = file.name;

            previewContainer.classList.add("visible");
        };

        reader.readAsDataURL(file);
    }


    // ---------------------------------------------------------
    // Remove Selected Image
    // ---------------------------------------------------------

    removeImage.addEventListener("click", (event) => {

        event.preventDefault();

        fileInput.value = "";
        imagePreview.src = "";
        fileName.textContent = "";

        previewContainer.classList.remove("visible");
    });


    // ---------------------------------------------------------
    // Drag & Drop
    // ---------------------------------------------------------

    ["dragenter", "dragover"].forEach((eventName) => {

        uploadArea.addEventListener(eventName, (event) => {

            event.preventDefault();
            event.stopPropagation();

            uploadArea.classList.add("dragover");
        });
    });


    ["dragleave", "drop"].forEach((eventName) => {

        uploadArea.addEventListener(eventName, (event) => {

            event.preventDefault();
            event.stopPropagation();

            uploadArea.classList.remove("dragover");
        });
    });


    uploadArea.addEventListener("drop", (event) => {

        const files = event.dataTransfer.files;

        if (files.length === 0) return;

        const file = files[0];

        if (!file.type.startsWith("image/")) {
            alert("Please drop a valid image file.");
            return;
        }

        fileInput.files = files;

        showPreview(file);
    });


    // ---------------------------------------------------------
    // Prevent Multiple Submissions
    // ---------------------------------------------------------

    uploadForm.addEventListener("submit", () => {

        if (!fileInput.files.length) {
            return;
        }

        predictButton.disabled = true;

        predictButton.querySelector("span:first-child").textContent =
            "Analyzing...";

        predictButton.querySelector(".button-arrow").textContent = "•••";
    });
});

// Set confidence bar width after the page loads
const confidenceFill = document.querySelector(".confidence-fill");

if (confidenceFill) {
    const confidence = parseFloat(
        confidenceFill.dataset.confidence
    );

    confidenceFill.style.width = `${confidence}%`;
}