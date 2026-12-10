(function () {
  document.querySelectorAll(".nav-drop-toggle").forEach(function (button) {
    button.addEventListener("click", function () {
      var drop = button.closest(".nav-drop");
      var open = drop.classList.toggle("is-open");
      button.setAttribute("aria-expanded", open ? "true" : "false");
    });
  });
  document.addEventListener("click", function (event) {
    document.querySelectorAll(".nav-drop.is-open").forEach(function (drop) {
      if (!drop.contains(event.target)) {
        drop.classList.remove("is-open");
        var button = drop.querySelector(".nav-drop-toggle");
        if (button) button.setAttribute("aria-expanded", "false");
      }
    });
  });
  document.addEventListener("keydown", function (event) {
    if (event.key !== "Escape") return;
    document.querySelectorAll(".nav-drop.is-open").forEach(function (drop) {
      drop.classList.remove("is-open");
      var button = drop.querySelector(".nav-drop-toggle");
      if (button) {
        button.setAttribute("aria-expanded", "false");
        button.focus();
      }
    });
  });

  var buttons = document.querySelectorAll("[data-filter]");
  if (!buttons.length) return;
  buttons.forEach(function (button) {
    button.addEventListener("click", function () {
      var key = button.getAttribute("data-filter");
      buttons.forEach(function (item) {
        item.setAttribute("aria-pressed", item === button ? "true" : "false");
      });
      document.querySelectorAll("[data-group]").forEach(function (block) {
        var show = key === "all" || block.getAttribute("data-group") === key;
        block.hidden = !show;
      });
    });
  });
})();
