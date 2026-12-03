/* Papa Panda — site interactions (no dependencies) */
(function () {
  'use strict';

  var root = document.documentElement;
  root.classList.add('js');
  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* Year */
  var year = document.getElementById('year');
  if (year) year.textContent = new Date().getFullYear();

  /* Reveal on scroll */
  var reveals = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window && !reduceMotion) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          var el = entry.target;
          // small stagger for siblings revealed together
          var siblings = Array.prototype.filter.call(el.parentNode.children, function (c) {
            return c.classList.contains('reveal');
          });
          el.style.transitionDelay = Math.min(siblings.indexOf(el), 6) * 70 + 'ms';
          el.classList.add('is-in');
          io.unobserve(el);
        }
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    reveals.forEach(function (el) { io.observe(el); });
  } else {
    reveals.forEach(function (el) { el.classList.add('is-in'); });
  }

  /* Rotating hero word: slides within a clipped line (transform only, always full contrast) */
  var rotator = document.querySelector('.rotator');
  if (rotator && !reduceMotion && rotator.animate) {
    var words = rotator.getAttribute('data-words').split('|');
    var i = 0;
    var heroEl = document.querySelector('.hero');
    var ease = 'cubic-bezier(.2, .8, .2, 1)';
    setInterval(function () {
      if (document.hidden || (heroEl && heroEl.classList.contains('is-offscreen'))) return;
      var out = rotator.animate(
        [{ transform: 'translateY(0)' }, { transform: 'translateY(-115%)' }],
        { duration: 420, easing: 'cubic-bezier(.6, 0, .8, .2)', fill: 'forwards' }
      );
      out.onfinish = function () {
        i = (i + 1) % words.length;
        rotator.textContent = words[i];
        rotator.animate(
          [{ transform: 'translateY(115%)' }, { transform: 'translateY(0)' }],
          { duration: 520, easing: ease }
        );
        out.cancel();
      };
    }, 2600);
  }

  /* Start infinite animations after load, and pause them while off-screen */
  function markLoaded() { root.classList.add('is-loaded'); }
  if (document.readyState === 'complete') markLoaded();
  else window.addEventListener('load', markLoaded);

  if ('IntersectionObserver' in window) {
    var animated = document.querySelectorAll('.hero, .clients, .marquee, .manifesto, .cta');
    var vo = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) { e.target.classList.toggle('is-offscreen', !e.isIntersecting); });
    });
    animated.forEach(function (el) { vo.observe(el); });
  }

  /* Count-up stats */
  var counters = document.querySelectorAll('[data-count]');
  if ('IntersectionObserver' in window && !reduceMotion) {
    var co = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        var el = entry.target;
        var target = parseInt(el.getAttribute('data-count'), 10);
        var start = performance.now();
        var dur = 1200;
        (function tick(now) {
          var p = Math.min((now - start) / dur, 1);
          var eased = 1 - Math.pow(1 - p, 3);
          el.textContent = Math.round(target * eased);
          if (p < 1) requestAnimationFrame(tick);
        })(start);
        co.unobserve(el);
      });
    }, { threshold: 0.6 });
    counters.forEach(function (el) { el.textContent = '0'; co.observe(el); });
  }

  /* Nav: border on scroll, hide on scroll down; pill nav between hero and footer.
     Uses IntersectionObserver instead of layout reads to avoid forced reflows. */
  var nav = document.querySelector('.nav');
  var pill = document.querySelector('.pill');
  var heroNode = document.querySelector('.hero');
  var footerNode = document.querySelector('.footer');
  var lastY = 0, ticking = false, heroVisible = true, footerVisible = false;

  function updatePill() {
    if (pill) pill.classList.toggle('is-visible', !heroVisible && !footerVisible);
  }
  if ('IntersectionObserver' in window && heroNode && footerNode) {
    new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.target === heroNode) heroVisible = e.isIntersecting;
        if (e.target === footerNode) footerVisible = e.isIntersecting;
      });
      updatePill();
    }, { rootMargin: '0px 0px -200px 0px' }).observe(heroNode);
    new IntersectionObserver(function (entries) {
      footerVisible = entries[0].isIntersecting;
      updatePill();
    }).observe(footerNode);
  }

  function onScroll() {
    var y = window.scrollY;
    nav.classList.toggle('is-scrolled', y > 8);
    nav.classList.toggle('is-hidden', y > 400 && y > lastY);
    lastY = y;
    ticking = false;
  }
  window.addEventListener('scroll', function () {
    if (!ticking) { requestAnimationFrame(onScroll); ticking = true; }
  }, { passive: true });

  /* Client logo banner: duplicate items for a seamless loop (after load, when idle) */
  function cloneLogos() {
    document.querySelectorAll('[data-marquee] .logos__track').forEach(function (track) {
      var frag = document.createDocumentFragment();
      Array.prototype.slice.call(track.children).forEach(function (item) {
        var clone = item.cloneNode(true);
        clone.setAttribute('aria-hidden', 'true');
        frag.appendChild(clone);
      });
      track.appendChild(frag);
    });
  }
  if (!reduceMotion) {
    window.addEventListener('load', function () {
      (window.requestIdleCallback || function (fn) { setTimeout(fn, 200); })(cloneLogos);
    });
  }

  /* External links always open in a new tab */
  document.querySelectorAll('a[href^="http"]').forEach(function (a) {
    if (a.hostname && a.hostname !== location.hostname) {
      a.target = '_blank';
      a.rel = 'noopener noreferrer';
    }
  });

  /* Consultation / email links: open the mail app, and copy the address as a fallback */
  var EMAIL = 'devpapapanda@gmail.com';
  var toast = document.querySelector('.toast');
  var toastTimer;
  function showToast(msg) {
    if (!toast) return;
    toast.textContent = msg;
    toast.hidden = false;
    requestAnimationFrame(function () { toast.classList.add('is-on'); });
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () {
      toast.classList.remove('is-on');
      setTimeout(function () { toast.hidden = true; }, 400);
    }, 4500);
  }
  document.querySelectorAll('[data-consult]').forEach(function (a) {
    a.addEventListener('click', function () {
      // Let the mailto: open normally; show a hint at once, and copy the address as a fallback.
      showToast('Opening your email app — or write to us at ' + EMAIL);
      if (navigator.clipboard && window.isSecureContext) {
        navigator.clipboard.writeText(EMAIL).then(function () {
          showToast('Opening your email app — ' + EMAIL + ' is also copied to your clipboard.');
        }, function () { /* keep the first message */ });
      }
    });
  });

  /* FAQ: keep only one open at a time */
  var details = document.querySelectorAll('.faq details');
  details.forEach(function (d) {
    d.addEventListener('toggle', function () {
      if (!d.open) return;
      details.forEach(function (other) { if (other !== d) other.open = false; });
    });
  });
})();
