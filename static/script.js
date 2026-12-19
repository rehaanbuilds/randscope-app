// Open dialogs
const openButtons = document.querySelectorAll("[data-dialog-open]");

openButtons.forEach(button => {
    const dialogId = button.dataset.dialogOpen;
    const dialog = document.getElementById(dialogId);

    button.addEventListener("click", () => {
        if (dialogId === "transaction-dialog") {
            const form = dialog.querySelector("form");

            form.reset();

            document.getElementById("transaction-dialog-title").textContent = "Add Transaction";
            document.getElementById("transaction-action").value = "add";
            document.getElementById("transaction-id").value = "";
            document.getElementById("submit-transaction").textContent = "Add Transaction";
        }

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

// Edit transactions
const editButtons = document.querySelectorAll("[data-edit-transaction]");

editButtons.forEach(button => {
    button.addEventListener("click", () => {
        const dialog = document.getElementById("transaction-dialog");

        document.getElementById("transaction-dialog-title").textContent = "Edit Transaction";
        document.getElementById("transaction-action").value = "edit";
        document.getElementById("transaction-id").value = button.dataset.id;

        document.getElementById("description").value = button.dataset.description;
        document.getElementById("type").value = button.dataset.type;
        document.getElementById("amount").value = button.dataset.amount;
        document.getElementById("category").value = button.dataset.category;
        document.getElementById("date").value = button.dataset.date;

        document.getElementById("submit-transaction").textContent = "Save Changes";

        dialog.showModal();
    });
});

// Delete transactions
const deleteButtons = document.querySelectorAll("[data-delete-transaction]");

deleteButtons.forEach(button => {
    button.addEventListener("click", () => {
        const dialog = document.getElementById("delete-transaction-dialog");

        document.getElementById("delete-transaction-id").value = button.dataset.id;

        dialog.showModal();
    });
});

// Settings navigation
const settingsTabs = document.querySelectorAll("[data-settings-tab]");

if (settingsTabs.length > 0) {
    function activateSettingsTab(selectedTab) {
        settingsTabs.forEach(tab => {
            const isSelected = tab === selectedTab;
            const panelId = `panel-${tab.dataset.settingsTab}`;
            const panel = document.getElementById(panelId);

            tab.classList.toggle("active", isSelected);
            tab.setAttribute("aria-selected", isSelected);
            tab.tabIndex = isSelected ? 0 : -1;

            panel.hidden = !isSelected;
        });
    }

    settingsTabs.forEach(tab => {
        // Switch when clicked
        tab.addEventListener("click", () => {
            activateSettingsTab(tab);
        });
    });

    // Set initially active tab
    const activeTab = document.querySelector(".settings-nav-button.active");
    activateSettingsTab(activeTab || settingsTabs[0]);
}

// Flash messages
const flashMessages = document.querySelectorAll(".flash-message");

flashMessages.forEach(message => {
    const closeButton = message.querySelector(".flash-close");

    function dismissMessage() {
        if (message.classList.contains("is-hiding")) {
            return;
        }
        
        message.classList.add("is-hiding");

        setTimeout(() => {
            message.remove();
        }, 250);
    }

    // Auto dismiss after 5 secs
    const timer = setTimeout(dismissMessage, 5000);

    // Manually dismiss via X
    closeButton.addEventListener("click", () => {
        clearTimeout(timer);
        dismissMessage();
    });
});