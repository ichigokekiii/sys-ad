"""Thin Flask shell for Address Card.

Gunicorn loads app:app. Lookup, roast, and grading live in the other
modules so this file only reads the request and fills the template.
"""

import os

from flask import Flask, jsonify, render_template, request

from csvlog import log_lookup
from fun import grade, map_embed, quiz_for, roast
from ipinfo import current_mode, lookup, resolve_query_ip
from places import search_places

app = Flask(__name__)


def _card_and_quiz(address=""):
    # A typed address wins over the visitor's own. Blank falls back.
    if address:
        query_ip = address
    else:
        mode = current_mode(os.environ)
        query_ip = resolve_query_ip(
            mode,
            request.headers.get("X-Forwarded-For"),
            request.remote_addr,
        )
    card = lookup(query_ip)
    return card, quiz_for(card.isp)


def _render(card, quiz, quiz_result, address=""):
    # The template keys stay in one place so GET and POST cannot diverge.
    return render_template(
        "index.html",
        card=card,
        roast=roast(card.isp, card.country_code),
        quiz=quiz,
        quiz_result=quiz_result,
        map_src=map_embed(card.latitude, card.longitude),
        notice=card.notice,
        address_value=address,
    )


@app.get("/")
def index():
    address = request.args.get("address", "").strip()
    card, quiz = _card_and_quiz(address)
    if address:
        try:
            log_lookup(card)
        except OSError:
            pass  # A full or read-only disk must not break the page.
    return _render(card, quiz, None, address)


@app.get("/places")
def places():
    return jsonify(search_places(request.args.get("q", "")))


@app.post("/quiz")
def quiz_post():
    # No session stores the answer. Look up again, rebuild the same quiz
    # from the ISP, and grade the posted choice on this request.
    address = request.form.get("address", "").strip()
    card, quiz = _card_and_quiz(address)
    return _render(card, quiz, grade(quiz, request.form.get("choice")), address)
