document.addEventListener('DOMContentLoaded', function() {
    const updateButton = document.getElementById('updateProfileBtn');
    
    updateButton.addEventListener('click', function(e) {
        const confirmed = confirm('Are you sure you want to update your profile?');
        if (!confirmed) {
            e.preventDefault();
        }
    });
});