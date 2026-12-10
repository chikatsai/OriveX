(function () {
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
