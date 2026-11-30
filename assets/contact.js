// Contact form: sends messages through Web3Forms (https://web3forms.com),
// which forwards them by email. The access key goes in the form's
// data-access-key attribute; it is safe to publish.
(function () {
  var form = document.querySelector('form.form-form');
  if (!form) return;
  var button = form.querySelector('button[type="submit"]');
  var status = document.createElement('p');
  status.className = 'vo-form-status';
  status.setAttribute('role', 'status');
  status.setAttribute('aria-live', 'polite');
  button.insertAdjacentElement('afterend', status);

  function field(name) { return form.querySelector('[name="' + name + '"]'); }
  function showError(input, show) {
    var combo = input.closest('.form-input-combo');
    var error = combo && combo.querySelector('.form-label-error');
    if (error) error.classList.toggle('form-display-none', !show);
    input.setAttribute('aria-invalid', show ? 'true' : 'false');
  }
  function valid(input) {
    if (input.type === 'checkbox') return input.checked;
    if (!input.value.trim()) return input.getAttribute('data-required') !== 'true';
    return input.type !== 'email' || input.checkValidity();
  }
  function say(text, ok) {
    status.textContent = text;
    status.classList.toggle('vo-form-status-error', !ok);
  }

  function checked() { return form.querySelectorAll('[data-required="true"], input[type="email"]'); }
  checked().forEach(function (input) {
    input.addEventListener(input.type === 'checkbox' ? 'change' : 'input', function () {
      if (valid(input)) showError(input, false);
    });
  });

  form.addEventListener('submit', function (event) {
    event.preventDefault();
    event.stopImmediatePropagation();
    var first = null;
    checked().forEach(function (input) {
      var ok = valid(input);
      showError(input, !ok);
      if (!ok && !first) first = input;
    });
    if (first) { first.focus(); say('', true); return; }

    var key = form.getAttribute('data-access-key');
    if (!key) {
      say('Sorry, the contact form is not connected yet. Please message me on Instagram or Facebook instead.', false);
      return;
    }
    if (field('botcheck').checked) return;

    var label = button.textContent;
    button.disabled = true;
    button.textContent = 'Sending…';
    say('', true);
    var email = field('email').value.trim();
    var data = {
      access_key: key,
      subject: 'New message from verdantoutpost.com',
      from_name: 'Verdant Outpost Games website',
      name: field('name').value.trim(),
      email: email || 'No email given',
      message: field('message').value.trim()
    };
    if (email) data.replyto = email;
    fetch('https://api.web3forms.com/submit', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify(data)
    })
      .then(function (response) { return response.json().catch(function () { return {}; }); })
      .then(function (data) {
        if (!data.success) throw new Error(data.message || 'not sent');
        form.reset();
        say('Thank you! Your message has been sent.', true);
      })
      .catch(function () {
        say('Sorry, your message could not be sent. Please try again later, or message me on Instagram or Facebook.', false);
      })
      .then(function () {
        button.disabled = false;
        button.textContent = label;
      });
  }, true);
})();
