// Open dialogs
const openButtons = document.querySelectorAll("[data-dialog-open]");

openButtons.forEach(button => {
    const dialogId = button.dataset.dialogOpen;
    const dialog = document.getElementById(dialogId);

    button.addEventListener("click", () => {
        dialog.showModal();
    });
});

// Close dialogs
const closeButtons = document.querySelectorAll("[data-dialog-close]");

closeButtons.forEach(button => {
    const dialog = button.closest("dialog");

    button.addEventListener("click", () => {
        dialog.close();
    });
});