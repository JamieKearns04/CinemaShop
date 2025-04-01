
function showSidebar(){
    let sidebar = document.querySelector('.sidebar');
    sidebar.style.display = 'flex';
    console.log("show");
}

function hideSideBar(){
    let sidebar = document.querySelector('.sidebar');
    sidebar.style.display = 'none';
    console.log("hide");
}

// Meant to hide sidebar on load
/*
document.addEventListener('DOMContentLoaded', function() {
    hideSideBar(); 
});
*/
