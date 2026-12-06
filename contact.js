(() => {
    'use strict';
    const open = document.getElementById('contact-open');
    const dialog = document.getElementById('contact-dialog');
    const form = document.getElementById('contact-form');
    const close = document.getElementById('contact-close');
    const status = document.getElementById('contact-status');
    if (!open || !dialog || !form || !close || !status || typeof dialog.showModal !== 'function') return;
    const submit = form.querySelector('button[type="submit"]');
    let sending = false;
    open.hidden = false;
    // Keep unfinished fields in the existing DOM when the dialog closes.
    // Do not persist personal contact details to browser storage.
    open.addEventListener('click', () => dialog.showModal());
    close.addEventListener('click', () => dialog.close());
    dialog.addEventListener('close', () => open.focus());
    // Dismiss only when both ends of a pointer gesture are on the backdrop.
    // This avoids closing when selecting text or dragging out of the dialog.
    const isBackdrop = (event) => {
        if (event.target !== dialog) return false;
        const bounds = dialog.getBoundingClientRect();
        return event.clientX < bounds.left || event.clientX > bounds.right ||
            event.clientY < bounds.top || event.clientY > bounds.bottom;
    };
    let startedOnBackdrop = false;
    dialog.addEventListener('pointerdown', (event) => {
        startedOnBackdrop = event.isPrimary && event.button === 0 && isBackdrop(event);
    });
    dialog.addEventListener('pointercancel', () => { startedOnBackdrop = false; });
    dialog.addEventListener('click', (event) => {
        if (startedOnBackdrop && isBackdrop(event)) dialog.close();
        startedOnBackdrop = false;
    });
    form.addEventListener('input', () => {
        if (!sending) status.textContent = '';
    });
    form.addEventListener('submit', async (event) => {
        event.preventDefault();
        if (sending || !form.reportValidity()) return;
        sending = true;
        submit.disabled = true;
        submit.textContent = 'Sending…';
        status.textContent = '';
        const controller = new AbortController();
        const timeout = setTimeout(() => controller.abort(), 20000);
        try {
            const response = await fetch(form.action, {
                method: 'POST',
                body: new FormData(form),
                headers: { Accept: 'application/json' },
                signal: controller.signal
            });
            const result = await response.json();
            if (!response.ok || result.ok !== true) {
                status.textContent = 'Your message could not be sent. Please try again, or contact me on LinkedIn!';
                return;
            }
            form.reset();
            status.textContent = 'Message received! Thanks for reaching out. 💜';
        } catch {
            status.textContent = 'Delivery could not be confirmed. Please check your connection or try again later!';
        } finally {
            clearTimeout(timeout);
            sending = false;
            submit.disabled = false;
            submit.textContent = 'Send message';
        }
    });
})();
