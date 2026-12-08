# -*- coding: utf-8 -*-
"""心理测评：量表中心、答题、计分与结果报告。"""
import json

from flask import (Blueprint, render_template, request, redirect, url_for,
                   flash, abort)

from ..extensions import db
from ..models.assessment import Scale, ScaleRecord
from ..services import assess_service
from ..utils.decorators import login_required, current_user

bp = Blueprint("assessment", __name__)


def _get_scale(code):
    scale = Scale.query.filter_by(code=code, is_active=True).first()
    if not scale:
        abort(404)
    return scale


@bp.route("/")
@login_required
def center():
    user = current_user()
    scales = Scale.query.filter_by(is_active=True).order_by(Scale.id).all()
    records = ScaleRecord.query.filter_by(user_id=user.id) \
        .order_by(ScaleRecord.created_at.desc()).limit(8).all()
    # 每个量表单独计数，用于“第 N 次”标签
    numbers, counter = {}, {}
    for r in ScaleRecord.query.filter_by(user_id=user.id) \
            .order_by(ScaleRecord.created_at.asc()).all():
        counter[r.scale_id] = counter.get(r.scale_id, 0) + 1
        numbers[r.id] = counter[r.scale_id]
    return render_template("assessment/index.html", active="assess",
                           scales=scales, records=records, numbers=numbers,
                           level_info=assess_service.level_info)


@bp.route("/<code>/quiz", methods=["GET", "POST"])
@login_required
def quiz(code):
    scale = _get_scale(code)
    questions = scale.questions.all()
    if request.method == "POST":
        answers = [request.form.get("a{}".format(i), 0, type=int)
                   for i in range(len(questions))]
        if len(answers) != len(questions):
            flash("答题数据不完整，请重新开始", "warn")
            return redirect(url_for("assessment.quiz", code=code))
        result = assess_service.compute_record(scale, answers)
        record = ScaleRecord(user_id=current_user().id, scale_id=scale.id,
                             answers=result["answers_json"],
                             total_score=result["total"], level=result["level"],
                             dims=result["dims_json"])
        db.session.add(record)
        db.session.commit()
        return redirect(url_for("assessment.result", record_id=record.id))
    return render_template("assessment/quiz.html", active="assess",
                           scale=scale, questions=questions,
                           options=questions[0].options.split(",") if questions else [])


@bp.route("/result/<int:record_id>")
@login_required
def result(record_id):
    user = current_user()
    record = ScaleRecord.query.filter_by(id=record_id, user_id=user.id).first_or_404()
    scale = record.scale
    previous = ScaleRecord.query.filter(
        ScaleRecord.user_id == user.id,
        ScaleRecord.scale_id == scale.id,
        ScaleRecord.id != record.id).order_by(ScaleRecord.created_at.desc()).first()

    answers = json.loads(record.answers or "[]")
    computed = assess_service.compute_record(scale, answers)
    # 优先展示入库时的维度数据
    dims = json.loads(record.dims or "[]") or computed["dims"]
    level = assess_service.level_info(record.level)
    return render_template(
        "assessment/result.html", active="assess",
        record=record, scale=scale, dims=dims, level=level,
        percent=computed["percent"],
        intro=assess_service.INTROS.get(record.level, ""),
        advice=assess_service.ADVICE.get(record.level, []),
        referral=record.level in ("moderate", "moderately_severe", "severe"),
        previous=previous,
        delta=(record.total_score - previous.total_score) if previous else None,
        record_no=assess_service.record_age_label(
            ScaleRecord.query.filter_by(user_id=user.id, scale_id=scale.id).all(), record),
    )
