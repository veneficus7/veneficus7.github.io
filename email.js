// The email address is never written into the HTML as one piece, so simple address-harvesting
// bots that scan pages for "name@domain" don't pick it up. This script joins it for people.
// Without JavaScript, the Contact section still shows it as "name (at) gmail.com".
(function () {
  var address = ["bahodirmurodillayev007", "gmail.com"].join("@");
  var links = document.querySelectorAll(".js-email");
  for (var i = 0; i < links.length; i++) {
    links[i].href = "mailto:" + address;
    // The Contact section shows the address itself; the profile card keeps its short label.
    if (links[i].closest(".contact-list")) links[i].textContent = address;
  }
})();
