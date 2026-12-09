const dialog = document.querySelector("#transaction-dialog");
const openButton = document.querySelector("#add-transaction");
const closeButton = document.querySelector("#close-dialog");

openButton.addEventListener("click", () => {
    dialog.showModal();
});

closeButton.addEventListener("click", () => {
    dialog.close();
});