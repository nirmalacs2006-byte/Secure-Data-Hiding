/* ==========================================================
   VEIL - Secure Image Steganography
   script.js
   Part 3A-1
========================================================== */

"use strict";

/* ==========================================================
   DOM ELEMENTS
========================================================== */

const $ = (selector) => document.querySelector(selector);
const $$ = (selector) => document.querySelectorAll(selector);

/* Navigation */

const menuBtn = $(".menu-btn");
const navLinks = $(".nav-links");

/* Toast */

const toast = $("#toast");
const toastText = $("#toastText");
const toastIcon = $("#toastIcon");

/* Loading */

const loadingOverlay = $("#loadingOverlay");
const loadingText = $("#loadingText");

/* ==========================================================
   UTILITY FUNCTIONS
========================================================== */

function formatBytes(bytes){

    if(bytes === 0) return "0 Bytes";

    const sizes = [
        "Bytes",
        "KB",
        "MB",
        "GB"
    ];

    const i = Math.floor(Math.log(bytes) / Math.log(1024));

    return (
        (bytes / Math.pow(1024, i)).toFixed(2)
        + " "
        + sizes[i]
    );

}

function showElement(el){

    if(!el) return;

    el.classList.remove("hidden");

}

function hideElement(el){

    if(!el) return;

    el.classList.add("hidden");

}

function setText(el,value){

    if(el){

        el.textContent = value;

    }

}

/* ==========================================================
   TOAST NOTIFICATION
========================================================== */

let toastTimer;

function showToast(message,type="success"){

    if(!toast) return;

    clearTimeout(toastTimer);

    toast.classList.remove("hidden");

    toast.classList.remove("success","error");

    toast.classList.add(type);

    toastText.textContent = message;

    if(type==="success"){

        toastIcon.className =
        "fa-solid fa-circle-check";

    }else{

        toastIcon.className =
        "fa-solid fa-circle-xmark";

    }

    requestAnimationFrame(()=>{

        toast.classList.add("show");

    });

    toastTimer = setTimeout(()=>{

        toast.classList.remove("show");

        setTimeout(()=>{

            toast.classList.add("hidden");

        },300);

    },3000);

}

/* ==========================================================
   LOADING OVERLAY
========================================================== */

function showLoading(text="Processing..."){

    if(!loadingOverlay) return;

    loadingText.textContent = text;

    loadingOverlay.classList.remove("hidden");

}

function hideLoading(){

    if(!loadingOverlay) return;

    loadingOverlay.classList.add("hidden");

}

/* ==========================================================
   MOBILE MENU
========================================================== */

if(menuBtn){

    menuBtn.addEventListener("click",()=>{

        navLinks.classList.toggle("active");

    });

}

$$(".nav-links a").forEach(link=>{

    link.addEventListener("click",()=>{

        navLinks.classList.remove("active");

    });

});

/* ==========================================================
   FILE PREVIEW
========================================================== */

function previewImage(file,imageElement){

    if(!file || !imageElement) return;

    const reader = new FileReader();

    reader.onload = e=>{

        imageElement.src = e.target.result;

    };

    reader.readAsDataURL(file);

}

/* ==========================================================
   PASSWORD STRENGTH
========================================================== */

function getPasswordStrength(password){

    let score = 0;

    if(password.length >= 8) score++;

    if(/[A-Z]/.test(password)) score++;

    if(/[a-z]/.test(password)) score++;

    if(/[0-9]/.test(password)) score++;

    if(/[^A-Za-z0-9]/.test(password)) score++;

    return score;

}

/* ==========================================================
   CHARACTER COUNTER
========================================================== */

function updateCounter(textarea,counter){

    if(!textarea || !counter) return;

    counter.textContent =
        `${textarea.value.length} / ${textarea.maxLength}`;

}

/* ==========================================================
   PROGRESS BAR
========================================================== */

function updateProgress(bar,percent){

    if(!bar) return;

    bar.style.width = percent + "%";

}
/* ==========================================================
   Part 3A-2
   Navigation + Animations + Common Helpers
========================================================== */

/* ==========================================================
   SMOOTH SCROLL
========================================================== */

$$('a[href^="#"]').forEach(link=>{

    link.addEventListener("click",function(e){

        const target=document.querySelector(
            this.getAttribute("href")
        );

        if(!target) return;

        e.preventDefault();

        target.scrollIntoView({

            behavior:"smooth",
            block:"start"

        });

    });

});

/* ==========================================================
   ACTIVE NAVIGATION
========================================================== */

const sections=$$("section[id]");

function updateActiveNav(){

    const scrollY=window.pageYOffset;

    sections.forEach(section=>{

        const sectionTop=section.offsetTop-120;
        const sectionHeight=section.offsetHeight;
        const id=section.getAttribute("id");

        const navLink=document.querySelector(
            `.nav-links a[href="#${id}"]`
        );

        if(!navLink) return;

        if(
            scrollY>=sectionTop &&
            scrollY<sectionTop+sectionHeight
        ){

            navLink.classList.add("active");

        }else{

            navLink.classList.remove("active");

        }

    });

}

window.addEventListener("scroll",updateActiveNav);

/* ==========================================================
   SCROLL REVEAL
========================================================== */

const revealItems=document.querySelectorAll(

".feature-card,.stat-card,.timeline-item,.action-card,.about-box,.tool-card,.faq-item"

);

const revealObserver=new IntersectionObserver(

(entries)=>{

entries.forEach(entry=>{

if(entry.isIntersecting){

entry.target.classList.add("show");

}

});

},

{

threshold:0.15

}

);

revealItems.forEach(item=>{

item.classList.add("hidden-reveal");

revealObserver.observe(item);

});

/* ==========================================================
   COPY TO CLIPBOARD
========================================================== */

async function copyText(text){

    try{

        await navigator.clipboard.writeText(text);

        showToast(
            "Copied successfully!"
        );

    }catch{

        showToast(
            "Unable to copy",
            "error"
        );

    }

}

/* ==========================================================
   FETCH HELPER
========================================================== */

async function postForm(url,formData){

    const response=await fetch(url,{

        method:"POST",

        body:formData

    });

    if(!response.ok){

        throw new Error(

            "Request failed"

        );

    }

    return response;

}

/* ==========================================================
   INITIALIZATION
========================================================== */

document.addEventListener(

"DOMContentLoaded",

()=>{

    updateActiveNav();

    console.log(

        "VEIL Frontend Initialized"

    );

}

);
/* ==========================================================
   PART 3B
   VEIL - HIDE MESSAGE MODULE
========================================================== */


document.addEventListener("DOMContentLoaded", () => {

    const $ = id => document.getElementById(id);

    const form = $("vhForm");

    if (!form) return;
    // Remove the selected carrier image

function removeCarrierImage() {

    if (busy) return;

    // Invalidate pending capacity requests
    uploadVersion++;

    selectedFile = null;
    capacity = 0;

    $("vhImage").value = "";

    // Release the previous image preview
    if (previewURL) {
        URL.revokeObjectURL(previewURL);
        previewURL = null;
    }

    $("vhPreview").removeAttribute("src");
    $("vhPreview").hidden = true;

    $("vhUploadText").hidden = false;

    // Reset image information
    $("vhFileName").textContent = "--";
    $("vhFileSize").textContent = "--";
    $("vhDimensions").textContent = "--";
    $("vhCapacity").textContent = "--";

    $("vhCapacityBar").style.width = "0%";

    $("vhRemoveBtn").hidden = true;

    $("vhStatus").textContent = "";

    updateUsage();
}


// Remove Image button

$("vhRemoveBtn").addEventListener("click", () => {

    removeCarrierImage();

});

const hideBrowseBtn = $("vhBrowseBtn");

if (hideBrowseBtn) {

    hideBrowseBtn.addEventListener("click", (event) => {

        event.preventDefault();
        event.stopPropagation();

        const fileInput = $("vhImage");

        if (fileInput && !fileInput.disabled) {

            fileInput.click();

        }

    });

}


    const imageInput = $("vhImage");
    const message = $("vhMessage");
    const password = $("vhPassword");
    const submit = $("vhSubmit");
    const dropZone = $("vhDropZone");

    let selectedFile = null;
    let capacity = null;
    let previewURL = null;
    let busy = false;
    let uploadVersion = 0;

    // Display status

    function showStatus(text, type) {
        $("vhStatus").textContent = text;
        $("vhStatus").className = "vh-" + type;
    }

    // Validate the message using UTF-8 bytes

    
function updateUsage() {

    const message = $("vhMessage").value;

    // Calculate actual message size in UTF-8 bytes
    const bytes = new TextEncoder().encode(message).length;

    const characters = Array.from(message).length;

    // Display character count
    $("vhCharCount").textContent =
        `${characters.toLocaleString()} characters`;

    // Check whether image capacity is available
    if (!Number.isFinite(capacity) || capacity <= 0) {

        $("vhByteCount").textContent =
            `${bytes.toLocaleString()} bytes`;

        $("vhCapacityBar").style.width = "0%";

        $("vhUsage").textContent =
            "Upload an image to calculate capacity.";

        $("vhSubmit").disabled = true;

        return;
    }

    // Display dynamic message limit
    $("vhByteCount").textContent =
        `${bytes.toLocaleString()} / ${capacity.toLocaleString()} bytes`;

    // Calculate used and remaining capacity
    const percent = (bytes / capacity) * 100;

    const remaining = capacity - bytes;

    const bar = $("vhCapacityBar");

    bar.style.width = `${Math.min(percent, 100)}%`;

    // Capacity validation
    if (bytes > capacity) {

        bar.style.background = "#ef4444";

        $("vhUsage").textContent =
            `Capacity exceeded by ${Math.abs(remaining).toLocaleString()} bytes`;

    } else {

        bar.style.background =
            percent >= 90 ? "#f59e0b" : "#22d3ee";

        $("vhUsage").textContent =
            `${percent.toFixed(2)}% used | ` +
            `${remaining.toLocaleString()} bytes remaining`;

    }

    // Enable or disable Encrypt button
    $("vhSubmit").disabled =
        busy ||
        !selectedFile ||
        bytes === 0 ||
        bytes > capacity ||
        $("vhPassword").value.length < 8;

}


    message.addEventListener("input", updateUsage);

    // Image upload and capacity API

    async function loadImage(file) {

        if (busy) return;

        const version = ++uploadVersion;

        selectedFile = null;
        capacity = null;

        if (previewURL) {
            URL.revokeObjectURL(previewURL);
            previewURL = null;
        }

        $("vhPreview").hidden = true;
        $("vhPreview").removeAttribute("src");
        $("vhUploadText").hidden = false;

        ["vhFileName", "vhFileSize",
         "vhDimensions", "vhCapacity"].forEach(id => {
            $(id).textContent = "--";
        });

        $("vhUsage").textContent =
            "Upload an image to calculate capacity.";

        updateUsage();

        if (!file) return;

        if (!/\.(png|jpg|jpeg|bmp)$/i.test(file.name)) {

            showStatus(
                "Please select a valid PNG, JPG or BMP image.",
                "error"
            );

            return;
        }

        if (file.size >= 32 * 1024 * 1024) {

            showStatus(
                "Please select an image smaller than 32 MB.",
                "error"
            );

            return;
        }

        selectedFile = file;
        $("vhRemoveBtn").hidden = false;

        previewURL = URL.createObjectURL(file);

        $("vhPreview").src = previewURL;
        $("vhPreview").hidden = false;
        $("vhUploadText").hidden = true;

        $("vhFileName").textContent = file.name;

        $("vhFileSize").textContent =
            `${(file.size / 1024).toFixed(2)} KB`;

        showStatus(
            "Analyzing image capacity...",
            "processing"
        );

        const data = new FormData();

        data.append("image", file);

        try {

            const response = await fetch("/api/capacity", {
                method: "POST",
                body: data
            });

            const result = await response.json();

            if (version !== uploadVersion) return;

            if (!response.ok) {
                throw new Error(result.error ||
                    "Unable to analyze image.");
            }

            capacity = Number(result.usable_message_bytes);

            if (!Number.isFinite(capacity)) {
                capacity = null;
                throw new Error("Invalid capacity response.");
            }

            $("vhDimensions").textContent =
                `${result.image_width} × ${result.image_height}`;

            $("vhCapacity").textContent =
                `${capacity.toLocaleString()} bytes`;

            showStatus(
                "Image analyzed successfully.",
                "success"
            );

        } catch (error) {

            if (version !== uploadVersion) return;

            capacity = null;

            showStatus(error.message, "error");
        }

        updateUsage();
    }

    imageInput.addEventListener("change", () => {
        loadImage(imageInput.files[0]);
    });

    // Drag and drop

    dropZone.addEventListener("dragover", event => {

        event.preventDefault();

        dropZone.classList.add("vh-dragging");
    });

    dropZone.addEventListener("dragleave", () => {

        dropZone.classList.remove("vh-dragging");
    });

    dropZone.addEventListener("drop", event => {

        event.preventDefault();

        dropZone.classList.remove("vh-dragging");

        loadImage(event.dataTransfer.files[0]);
    });

    // Show or hide password

   
$("vhToggle").addEventListener("click", () => {

    const passwordInput = $("vhPassword");
    const toggleButton = $("vhToggle");

    const isHidden = passwordInput.type === "password";

    passwordInput.type = isHidden
        ? "text"
        : "password";

    toggleButton.textContent = isHidden
        ? "Hide"
        : "Show";

    toggleButton.setAttribute(
        "aria-label",
        isHidden ? "Hide password" : "Show password"
    );

});

    // Basic password strength indicator

    password.addEventListener("input", () => {

        const value = password.value;

        let score = 0;

        if (value.length >= 8) score++;
        if (value.length >= 12) score++;
        if (/[a-z]/.test(value)) score++;
        if (/[A-Z]/.test(value)) score++;
        if (/[0-9]/.test(value)) score++;
        if (/[^A-Za-z0-9]/.test(value)) score++;

        let strength = "Weak";
        let color = "#ef4444";

        if (value.length >= 12 && score >= 5) {

            strength = "Strong";
            color = "#22c55e";

        } else if (value.length >= 8 && score >= 3) {

            strength = "Moderate";
            color = "#f59e0b";
        }

        $("vhStrengthBar").style.width =
            `${value ? (score / 6) * 100 : 0}%`;

        $("vhStrengthBar").style.background = color;

        $("vhStrength").textContent = value
            ? `Password strength: ${strength}`
            : "Password strength: --";

        updateUsage();
    });

    // Encrypt and embed message

    form.addEventListener("submit", async event => {

        event.preventDefault();

        updateUsage();

        if (submit.disabled) return;

        busy = true;

        imageInput.disabled = true;
        message.disabled = true;
        password.disabled = true;

        updateUsage();

        submit.textContent = "Encrypting & Embedding...";

        showStatus(
            "Processing your encrypted message...",
            "processing"
        );

        const data = new FormData();

        data.append("image", selectedFile);
        data.append("message", message.value);
        data.append("password", password.value);

        try {

            const response = await fetch("/api/embed", {
                method: "POST",
                body: data
            });

            if (!response.ok) {

                const result = await response.json();

                throw new Error(result.error ||
                    "Embedding failed.");
            }

            const blob = await response.blob();

            const url = URL.createObjectURL(blob);

            const link = document.createElement("a");

            link.href = url;

            link.download = selectedFile.name
                .replace(/\.[^.]+$/, "") + "_stego.png";

            document.body.appendChild(link);

            link.click();
            link.remove();

            setTimeout(() => URL.revokeObjectURL(url), 1000);

            showStatus(
                "Success! Your stego image has been generated.",
                "success"
            );

        } catch (error) {

            showStatus(error.message, "error");

        } finally {

            busy = false;

            imageInput.disabled = false;
            message.disabled = false;
            password.disabled = false;

            submit.textContent = "Encrypt & Hide Message";

            updateUsage();
        }
    });

    // Reset dashboard

    form.addEventListener("reset", event => {

        if (busy) {
            event.preventDefault();
            return;
        }

        uploadVersion++;

        selectedFile = null;
        capacity = null;

        if (previewURL) {
            URL.revokeObjectURL(previewURL);
            previewURL = null;
        }

        $("vhPreview").hidden = true;
        $("vhPreview").removeAttribute("src");
        $("vhUploadText").hidden = false;

        ["vhFileName", "vhFileSize",
         "vhDimensions", "vhCapacity"].forEach(id => {

            $(id).textContent = "--";
        });

        $("vhCapacityBar").style.width = "0%";
        $("vhStrengthBar").style.width = "0%";

        $("vhStrength").textContent =
            "Password strength: --";

        $("vhUsage").textContent =
            "Upload an image to calculate capacity.";

        password.type = "password";

        $("vhToggle").textContent = "Show";

        $("vhStatus").textContent = "";

        setTimeout(updateUsage, 0);
    });

    updateUsage();
});

/* ==========================================================
   Part 3C-1
   Reveal Message - Upload & Preview
========================================================== */

/* ==========================================================
   DOM REFERENCES
========================================================== */


/* =========================================
   VEIL - NEW REVEAL MESSAGE MODULE
========================================= */

document.addEventListener("DOMContentLoaded", () => {

    const $ = id => document.getElementById(id);

    const form = $("vrForm");

    if (!form) return;

    const imageInput = $("vrImage");
    const password = $("vrPassword");
    const message = $("vrMessage");
    const submit = $("vrSubmit");
    const dropZone = $("vrDropZone");

    let selectedFile = null;
    let previewURL = null;
    let busy = false;
    let imageVersion = 0;

    /* Status messages */

    function showStatus(text, type) {

        $("vrStatus").textContent = text;

        $("vrStatus").className = "vh-" + type;

    }

    /* Form validation */

    function validateForm() {

        submit.disabled =
            busy ||
            !selectedFile ||
            !password.value;

    }

    /* Clear recovered message */

    function clearResult() {

        message.value = "";

        $("vrCharCount").textContent =
            "0 characters";

        $("vrByteCount").textContent =
            "0 bytes";

        $("vrVerification").hidden = true;

        $("vrCopy").disabled = true;

        $("vrDownload").disabled = true;

    }

    /* Reset image information */

    function clearImage() {

        selectedFile = null;

        if (previewURL) {

            URL.revokeObjectURL(previewURL);

            previewURL = null;

        }

        $("vrPreview").hidden = true;

        $("vrPreview").removeAttribute("src");

        $("vrUploadText").hidden = false;

        [
            "vrFileName",
            "vrFileSize",
            "vrDimensions",
            "vrFormat"

        ].forEach(id => {

            $(id).textContent = "--";

        });

    }

    /* Upload and preview */

    function loadImage(file) {

        if (busy) return;

        const version = ++imageVersion;

        clearResult();

        clearImage();

        $("vrStatus").textContent = "";

        validateForm();

        if (!file) return;

        if (!/\.png$/i.test(file.name)) {

            showStatus(
                "Please upload the original PNG stego image.",
                "error"
            );

            return;

        }

        if (file.size >= 32 * 1024 * 1024) {

            showStatus(
                "Please select an image smaller than 32 MB.",
                "error"
            );

            return;

        }

        previewURL = URL.createObjectURL(file);

        const img = new Image();

        showStatus(
            "Validating image...",
            "processing"
        );

        img.onload = () => {

            if (version !== imageVersion) return;

            selectedFile = file;

            $("vrPreview").src = previewURL;

            $("vrPreview").hidden = false;

            $("vrUploadText").hidden = true;

            $("vrFileName").textContent =
                file.name;

            $("vrFileSize").textContent =
                `${(file.size / 1024).toFixed(2)} KB`;

            $("vrDimensions").textContent =
                `${img.width} × ${img.height}`;

            $("vrFormat").textContent = "PNG";

            showStatus(
                "Image loaded. Enter the original password.",
                "success"
            );

            validateForm();

        };

        img.onerror = () => {

            if (version !== imageVersion) return;

            clearImage();

            showStatus(
                "Unable to read the selected image.",
                "error"
            );

            validateForm();

        };

        img.src = previewURL;

    }

    imageInput.addEventListener("change", () => {

        loadImage(imageInput.files[0]);

    });

    /* Drag and drop */

    dropZone.addEventListener("dragover", event => {

        event.preventDefault();

        if (!busy) {

            dropZone.classList.add("vh-dragging");

        }

    });

    dropZone.addEventListener("dragleave", () => {

        dropZone.classList.remove("vh-dragging");

    });

    dropZone.addEventListener("drop", event => {

        event.preventDefault();

        dropZone.classList.remove("vh-dragging");

        if (busy) return;

        loadImage(event.dataTransfer.files[0]);

    });

    /* Password visibility */

    $("vrToggle").addEventListener("click", () => {

        const hidden = password.type === "password";

        password.type = hidden
            ? "text"
            : "password";

        $("vrToggle").textContent = hidden
            ? "Hide"
            : "Show";

    });

    password.addEventListener("input", () => {

        clearResult();

        $("vrStatus").textContent = "";

        validateForm();

    });

    /* Extract and decrypt */

    form.addEventListener("submit", async event => {

        event.preventDefault();

        validateForm();

        if (submit.disabled) return;

        busy = true;

        clearResult();

        imageInput.disabled = true;

        password.disabled = true;

        $("vrToggle").disabled = true;

        $("vrProcessing").hidden = false;

        submit.textContent = "Decrypting...";

        validateForm();

        showStatus(
            "Recovering your encrypted message...",
            "processing"
        );

        const data = new FormData();

        data.append("image", selectedFile);

        data.append("password", password.value);

        try {

            const response = await fetch("/api/extract", {

                method: "POST",

                body: data

            });

            const result = await response.json();

            if (!response.ok) {

                throw new Error(
                    result.error ||
                    "Unable to recover the message."
                );

            }

            if (typeof result.message !== "string") {

                throw new Error(
                    "Invalid response from the server."
                );

            }

            message.value = result.message;

            const bytes = new TextEncoder()
                .encode(result.message).length;

            $("vrByteCount").textContent =
                `${bytes} bytes`;

            $("vrCharCount").textContent =
                `${result.message.length} characters`;

            $("vrVerification").hidden = false;

            $("vrCopy").disabled = false;

            $("vrDownload").disabled = false;

            showStatus(
                "Secret message recovered successfully!",
                "success"
            );

        } catch (error) {

            clearResult();

            showStatus(error.message, "error");

        } finally {

            busy = false;

            imageInput.disabled = false;

            password.disabled = false;

            $("vrToggle").disabled = false;

            $("vrProcessing").hidden = true;

            submit.textContent =
                "Extract & Decrypt Message";

            validateForm();

        }

    });

    /* Copy recovered message */

    $("vrCopy").addEventListener("click", async () => {

        try {

            await navigator.clipboard.writeText(
                message.value
            );

            showStatus(
                "Message copied to clipboard.",
                "success"
            );

        } catch {

            showStatus(
                "Unable to copy. Select the message manually.",
                "error"
            );

        }

    });

    /* Download recovered message */

    $("vrDownload").addEventListener("click", () => {

        if ($("vrDownload").disabled) return;

        const blob = new Blob(
            [message.value],
            { type: "text/plain;charset=utf-8" }
        );

        const url = URL.createObjectURL(blob);

        const link = document.createElement("a");

        link.href = url;

        link.download = "recovered_message.txt";

        document.body.appendChild(link);

        link.click();

        link.remove();

        setTimeout(() => {

            URL.revokeObjectURL(url);

        }, 1000);

        showStatus(
            "Message exported as a plaintext TXT file.",
            "success"
        );

    });

    /* Reset complete dashboard */

    form.addEventListener("reset", event => {

        if (busy) {

            event.preventDefault();

            return;

        }

        imageVersion++;

        clearImage();

        clearResult();

        password.type = "password";

        $("vrToggle").textContent = "Show";

        $("vrStatus").textContent = "";

        $("vrProcessing").hidden = true;

        setTimeout(validateForm, 0);

    });

    validateForm();

    console.log(
        "VEIL Reveal Module Initialized Successfully"
    );

});

/* ==========================================================
   Part 3C-2
   Reveal API
========================================================== */

