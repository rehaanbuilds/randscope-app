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