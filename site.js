// Progressive enhancement only — every page is fully readable with this file absent.
document.addEventListener('DOMContentLoaded', function () {
  var yearEl = document.getElementById('year');
  if (yearEl) yearEl.textContent = new Date().getFullYear();

  // Close the nav <details> dropdown when a link inside it is clicked
  // or when the visitor clicks outside of it.
  var menu = document.querySelector('details.menu');
  if (menu) {
    menu.addEventListener('click', function (e) {
      if (e.target.tagName === 'A') menu.removeAttribute('open');
    });
    document.addEventListener('click', function (e) {
      if (!menu.contains(e.target)) menu.removeAttribute('open');
    });
  }

  // Contact form -> mailto (only present on contact.html).
  // Works without JS too: the form's own action/method attributes
  // and the noscript email link below it are the no-JS fallback.
  var form = document.getElementById('contactForm');
  if (form) {
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var name = document.getElementById('cName').value;
      var email = document.getElementById('cEmail').value;
      var message = document.getElementById('cMessage').value;
      var subject = encodeURIComponent('Website enquiry from ' + name);
      var body = encodeURIComponent(message + '\n\n— ' + name + ' (' + email + ')');
      window.location.href = 'mailto:' + atob(form.dataset.m) + '?subject=' + subject + '&body=' + body;
    });
  }
});

/* Homepage fixed layout: let the mouse wheel scroll the project grid even when
   the pointer is over the header/headline area (only the grid scrolls). */
(function(){
  var gs=document.querySelector('.grid-scroll');
  if(!gs) return;
  document.addEventListener('wheel',function(e){
    if(gs.contains(e.target)) return;
    if(e.target.closest && e.target.closest('details.menu[open]')) return;
    if(gs.scrollHeight<=gs.clientHeight) return;
    gs.scrollTop+=e.deltaY;
  },{passive:true});
})();

// Click-to-load SoundCloud player (v3.17)
document.querySelectorAll('.player-box').forEach(function (box) {
  var btn = box.querySelector('.player-btn');
  if (!btn) return;
  btn.addEventListener('click', function () {
    var f = document.createElement('iframe');
    f.src = box.getAttribute('data-src');
    f.width = '100%'; f.height = box.getAttribute('data-height') || '450'; f.setAttribute('allow', 'autoplay; encrypted-media'); f.setAttribute('title', 'SoundCloud playlist');
    f.style.border = '0';
    box.innerHTML = ''; box.appendChild(f);
  });
});

// header gets a light background only once the page is scrolled (keeps the medusa's head visible at the top)
(function(){var h=document.querySelector('header');if(!h)return;function f(){h.classList.toggle('scrolled',window.scrollY>12);}window.addEventListener('scroll',f,{passive:true});f();})();
