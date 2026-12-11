---
layout: page
title: Contact
permalink: "/contact/"
description: "Get in touch with the UR Cristiano FC team. Whether you have questions, feedback, or collaboration inquiries, we’re here to connect with fellow Cristiano Ronaldo fans and readers worldwide."
comments: false
---
<form id="contact-form" data-script-url="{{ site.contact_script_url }}" data-contact-email="{{ site.email }}">
<p class="mb-4">Thank you for your interest in getting in touch with us. Please fill the form below or you can also  📧 email your query to us at <a href="mailto:{{ site.email }}">{{ site.email }}</a>
. We will reply as soon as possible!</p>
<input type="hidden" name="site" value="{{ site.title }}">
<input type="text" name="_gotcha" style="display:none" tabindex="-1" autocomplete="off">
<div class="form-group row">
<div class="col-md-6">
<input class="form-control" type="text" name="name" placeholder="Name*" required>
</div>
<div class="col-md-6">
<input class="form-control" type="email" name="_replyto" placeholder="E-mail Address*" required>
</div>
</div>
<textarea rows="8" class="form-control mb-3" name="message" placeholder="Message*" required></textarea>
<button class="btn btn-dark" type="submit" id="contact-submit">Send</button>
<div id="contact-status" class="mt-3" role="status" aria-live="polite"></div>
</form>
<script src="{{ site.baseurl }}/assets/js/contact-form.js" defer></script>