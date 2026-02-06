from flask import Blueprint, render_template, request, flash, redirect, url_for, g
from mod_auth.controllers import login_required, check_access_rights
from mod_auth.models import Role
from mod_bisect.forms import BisectForm
from mod_bisect.models import BisectJob, BisectStatus
from mod_regression.models import RegressionTest
from decorators import template_renderer

mod_bisect = Blueprint('bisect', __name__, url_prefix='/bisect', template_folder='templates')

@mod_bisect.route('/<int:regression_id>', methods=['GET', 'POST'])
@login_required
@check_access_rights([Role.contributor, Role.admin])
@template_renderer()
def start(regression_id):
    test = RegressionTest.query.filter(RegressionTest.id == regression_id).first()
    if not test:
        flash("Test not found")
        return redirect(url_for('regression.index'))
        
    form = BisectForm(request.form)
    if form.validate_on_submit():
        job = BisectJob(
            regression_test_id=regression_id,
            good_commit=form.good_commit.data,
            bad_commit=form.bad_commit.data
        )
        g.db.add(job)
        g.db.commit()
        flash(f"Bisect job started for Test {regression_id}")
        return redirect(url_for('bisect.view', job_id=job.id))
        
    return {'form': form, 'test': test}

@mod_bisect.route('/view/<int:job_id>')
@login_required
@template_renderer()
def view(job_id):
    job = BisectJob.query.get(job_id)
    if not job:
        flash("Job not found")
        return redirect(url_for('regression.index'))
    return {'job': job}
