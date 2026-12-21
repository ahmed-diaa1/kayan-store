// KAYAN storefront — small progressive enhancements, no dependencies.
(function () {
  "use strict";

  // Filter form: submit shortly after a change, without a full re-render loop.
  var filterForm = document.querySelector("[data-filter-form]");
  if (filterForm) {
    var timer = null;
    filterForm.addEventListener("change", function (event) {
      if (event.target.matches("[data-autosubmit]")) {
        filterForm.submit();
      }
    });
    filterForm.addEventListener("input", function (event) {
      if (!event.target.matches("input[type='search'][data-autosubmit]")) return;
      clearTimeout(timer);
      timer = setTimeout(function () { filterForm.submit(); }, 450);
    });
  }

  // Quantity steppers.
  document.querySelectorAll("[data-qty]").forEach(function (box) {
    var input = box.querySelector(".qty__input");
    var max = parseInt(input.getAttribute("max") || "20", 10);
    box.querySelector("[data-qty-up]").addEventListener("click", function () {
      input.value = Math.min(max, (parseInt(input.value, 10) || 1) + 1);
    });
    box.querySelector("[data-qty-down]").addEventListener("click", function () {
      input.value = Math.max(1, (parseInt(input.value, 10) || 1) - 1);
    });
  });

  // Card number grouping, and the sandbox test card button.
  var cardInput = document.querySelector("[data-card-input]");
  if (cardInput) {
    cardInput.addEventListener("input", function () {
      var digits = cardInput.value.replace(/\D/g, "").slice(0, 19);
      cardInput.value = digits.replace(/(.{4})/g, "$1 ").trim();
    });
  }
  var fillCard = document.querySelector("[data-fill-test-card]");
  if (fillCard) {
    fillCard.addEventListener("click", function () {
      var form = fillCard.closest("form");
      form.querySelector("[name='card_number']").value = "4242 4242 4242 4242";
      form.querySelector("[name='exp_month']").value = "12";
      form.querySelector("[name='exp_year']").value = "29";
      form.querySelector("[name='cvc']").value = "123";
    });
  }

  // Destructive admin actions ask once.
  document.querySelectorAll("form[data-confirm]").forEach(function (form) {
    form.addEventListener("submit", function (event) {
      if (!window.confirm(form.getAttribute("data-confirm"))) {
        event.preventDefault();
      }
    });
  });
})();

// Rating distribution bars: the width arrives as a data attribute so the page
// still carries no inline styles (the CSP forbids them).
document.querySelectorAll(".rating-bars__fill").forEach(function (bar) {
  var width = parseFloat(bar.getAttribute("data-width") || "0");
  if (width > 0) {
    bar.style.width = Math.max(3, Math.min(100, width)) + "%";
  }
});
