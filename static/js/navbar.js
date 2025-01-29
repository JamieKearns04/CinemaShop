
function showSidebar(){
    let sidebar = document.querySelector('.sidebar');
    sidebar.style.display = 'flex';
}

function hideSideBar(){
    let sidebar = document.querySelector('.sidebar');
    sidebar.style.display = 'none';
}

// Meant to hide sidebar on load
/*
document.addEventListener('DOMContentLoaded', function() {
    hideSideBar(); 
});
*/
