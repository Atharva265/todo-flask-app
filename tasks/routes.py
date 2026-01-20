from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models import Task
from extensions import db
from datetime import datetime, date


tasks_bp = Blueprint('tasks', __name__)


@tasks_bp.route('/home', methods=['GET', 'POST'])
@login_required
def home():
    today = date.today()

    base_query = Task.query.filter_by(user_id=current_user.id, deadline=today)
    stats={
        'total': base_query.count(),
        'pending': base_query.filter(Task.status == 'Pending').count(),
        'progress': base_query.filter(Task.status == 'In Progress').count(),
        'complete': base_query.filter(Task.status == 'Complete').count()
    }
    
    tasks = Task.query.filter_by(user_id=current_user.id)

    if request.args.get('priority'):
        tasks = tasks.filter_by(priority=request.args.get('priority'))
    status = request.args.get('status')
    if status:
        if status == "Overdue":
            tasks = tasks.filter(
                Task.deadline < today,
                Task.status != "Complete"
            )
        else:
            tasks = tasks.filter(Task.status == status)
    if request.args.get('frequency'):
        tasks = tasks.filter_by(frequency=request.args.get('frequency'))
    if request.args.get('deadline'):
        tasks = tasks.filter(Task.deadline == request.args.get('deadline'))


    tasks = tasks.all()
    return render_template('home.html', tasks=tasks, stats=stats, today=today)


@tasks_bp.route('/add', methods=['POST'])
@login_required
def add_task():
    deadline_date = datetime.strptime(
        request.form['deadline'], "%Y-%m-%d"
    ).date()
    
    task = Task(
        user_id=current_user.id,
        title=request.form['title'],
        description=request.form['description'],
        deadline=deadline_date,
        frequency=request.form['frequency'],
        status=request.form['status'],
        priority=request.form['priority']
    )
    db.session.add(task)
    db.session.commit()
    flash('Task added successfully', 'success')
    return redirect(url_for('tasks.home'))


@tasks_bp.route('/delete/<int:id>')
@login_required
def delete_task(id):
    task = Task.query.get_or_404(id)
    if task.user_id == current_user.id:
        db.session.delete(task)
        db.session.commit()
        flash('Task deleted successfully', 'success')
    return redirect(url_for('tasks.home'))


@tasks_bp.route('/update/<int:id>', methods=['POST'])
@login_required
def update_task(id):
    task = Task.query.get_or_404(id)
    if task.user_id == current_user.id:
        task.title = request.form['title']
        task.description = request.form['description']
        task.deadline = datetime.strptime(
            request.form['deadline'], "%Y-%m-%d"
        ).date()
        task.frequency = request.form['frequency']
        task.status = request.form['status']
        task.priority = request.form['priority']
        db.session.commit()
        flash('Task updated successfully', 'success')
    return redirect(url_for('tasks.home'))