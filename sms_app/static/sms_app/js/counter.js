// Live character count, SMS segment estimate and double-submit protection.
(function () {
  'use strict';

  var LIMIT = 1600;
  var form = document.getElementById('sms-form');
  var textarea = document.getElementById('id_message');
  var counter = document.getElementById('counter');
  var button = document.getElementById('send-button');
  if (!form || !textarea || !counter) { return; }

  // Characters in the GSM-7 alphabet use 1 unit each.
  var GSM_BASIC = '@£$¥èéùìòÇ\nØø\rÅåΔ_ΦΓΛΩΠΨΣΘΞÆæßÉ !"#¤%&\'()*+,-./0123456789:;<=>?' +
                  '¡ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÑÜ§¿abcdefghijklmnopqrstuvwxyzäöñüà';
  // These GSM-7 extension characters use 2 units each.
  var GSM_EXTENDED = '^{}\\[~]|€';

  function estimate(text) {
    var units = 0;
    var gsm = true;
    for (var i = 0; i < text.length; i++) {
      var ch = text.charAt(i);
      if (GSM_BASIC.indexOf(ch) !== -1) { units += 1; }
      else if (GSM_EXTENDED.indexOf(ch) !== -1) { units += 2; }
      else { gsm = false; break; }
    }
    if (gsm) {
      return { segments: units <= 160 ? 1 : Math.ceil(units / 153), unicode: false };
    }
    // Emoji and other characters: UCS-2 uses UTF-16 units (an emoji is 2).
    units = text.length;
    return { segments: units <= 70 ? 1 : Math.ceil(units / 67), unicode: true };
  }

  function update() {
    // The server counts a new line as one character, so do the same here.
    var text = textarea.value.replace(/\r\n?/g, '\n');
    var count = text.length;
    var line = count + ' / ' + LIMIT + ' characters';

    if (count > 0) {
      var est = estimate(text);
      line += ' \u00b7 about ' + est.segments + (est.segments === 1 ? ' SMS segment' : ' SMS segments');
      if (est.unicode) { line += ' (emoji or special characters)'; }
    }
    if (count > LIMIT) { line += ' \u00b7 ' + (count - LIMIT) + ' over the limit'; }

    counter.textContent = line;
    counter.classList.toggle('over', count > LIMIT);
    counter.classList.toggle('near', count > LIMIT * 0.9 && count <= LIMIT);
  }

  textarea.addEventListener('input', update);
  update();

  // Disable the button once the form is submitted so a double-click
  // cannot send the message twice.
  form.addEventListener('submit', function () {
    if (button) {
      button.disabled = true;
      button.textContent = 'Sending\u2026';
    }
  });

  // Re-enable if the user comes back with the browser Back button.
  window.addEventListener('pageshow', function (event) {
    if (event.persisted && button) {
      button.disabled = false;
      button.textContent = 'Send SMS';
    }
  });
})();
