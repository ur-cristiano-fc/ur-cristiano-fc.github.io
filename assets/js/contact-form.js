(function () {
  var form = document.getElementById('contact-form');
  if (!form) return;

  var submitBtn = document.getElementById('contact-submit');
  var statusEl = document.getElementById('contact-status');
  var defaultBtnText = submitBtn ? submitBtn.textContent : 'Send';
  var contactEmail = (form.dataset.contactEmail || 'ur.cristiano.help@gmail.com').trim();

  function showStatus(type, message) {
    if (!statusEl) return;
    statusEl.className = 'mt-3 alert alert-' + type;
    statusEl.textContent = message;
  }

  form.addEventListener('submit', async function (event) {
    event.preventDefault();

    if (!form.checkValidity()) {
      form.reportValidity();
      return;
    }

    var honeypot = form.elements._gotcha;
    if (honeypot && honeypot.value) {
      form.reset();
      showStatus('success', 'Thank you! Your message has been sent.');
      return;
    }

    var scriptUrl = (form.dataset.scriptUrl || '').trim();
    if (!scriptUrl) {
      console.warn('Contact form script URL is not configured in _config.yml (contact_script_url).');
      showStatus('danger', 'The contact form is temporarily unavailable. Please email us at ' + contactEmail + '.');
      return;
    }

    if (submitBtn) {
      submitBtn.disabled = true;
      submitBtn.textContent = 'Sending...';
    }
    if (statusEl) {
      statusEl.className = 'mt-3';
      statusEl.textContent = '';
    }

    try {
      var params = new URLSearchParams(new FormData(form));
      params.append('page_url', window.location.href);

      var response = await fetch(scriptUrl, {
        method: 'POST',
        body: params
      });

      if (!response.ok) {
        throw new Error('HTTP ' + response.status);
      }

      var data = await response.json();
      if (data.status !== 'success') {
        throw new Error(data.message || 'Submission failed');
      }

      form.reset();
      showStatus('success', 'Thank you! Your message has been received. We will reply soon.');
    } catch (err) {
      console.error('Contact form submission error:', err);
      showStatus('danger', 'Could not send message right now. Please email us directly at ' + contactEmail + '.');
    } finally {
      if (submitBtn) {
        submitBtn.disabled = false;
        submitBtn.textContent = defaultBtnText;
      }
    }
  });
})();
