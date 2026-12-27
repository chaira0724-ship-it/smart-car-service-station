// Adds a show/hide eye button to every password box on the page.
(function () {
    const style = document.createElement("style");
    style.textContent = `
        .password-box { position: relative; }
        .password-box input { margin: 0; padding-right: 44px; }
        /* Edge adds its own eye; keep only ours. */
        .password-box input::-ms-reveal { display: none; }
        .password-box .eye-btn, .password-box .eye-btn:hover {
            position: absolute; top: 0; right: 0; width: 40px; height: 100%;
            margin: 0; padding: 0; display: flex; align-items: center; justify-content: center;
            background: none !important; border: none; border-radius: 6px; color: #64748b !important; cursor: pointer;
        }
        .password-box .eye-btn[aria-pressed="true"] { color: #2563eb !important; }
        .password-box .eye-btn[aria-pressed="true"] .slash { display: none; }
        /* Django admin: fixed-width boxes, except on its login page. */
        #content-main .password-box { display: inline-block; }
        .login #content-main .password-box { display: block; }
    `;
    document.head.append(style);

    document.querySelectorAll('input[type="password"]').forEach(function (input) {
        const label = input.labels[0] ? input.labels[0].textContent.replace(":", "").trim().toLowerCase() : "password";
        const box = document.createElement("div");
        box.className = "password-box";
        box.style.margin = getComputedStyle(input).margin;
        input.replaceWith(box);
        box.append(input);
        box.insertAdjacentHTML("beforeend", `
            <button type="button" class="eye-btn" aria-pressed="false">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M1 12s4-7 11-7 11 7 11 7-4 7-11 7S1 12 1 12z"/><circle cx="12" cy="12" r="3"/><path class="slash" d="M3 3l18 18"/></svg>
            </button>`);
        const button = box.lastElementChild;
        button.setAttribute("aria-label", "Show " + label);
        button.setAttribute("aria-controls", input.id);
        button.addEventListener("click", function () {
            const show = input.type === "password";
            input.type = show ? "text" : "password";
            button.setAttribute("aria-pressed", show);
        });
    });
})();
