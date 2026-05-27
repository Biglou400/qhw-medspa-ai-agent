"""Chart generation API routes"""
from flask import Blueprint, request, jsonify
from datetime import datetime, timedelta
import sys
import os

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

charts_bp = Blueprint('charts', __name__)

# Will be initialized in main.py
db = None
ProgressEntry = None
LabResult = None
WorkoutLog = None
MedicationLog = None
ChartGenerator = None

def init_charts_routes(database, models, chart_gen):
    """Initialize routes with database, models, and chart generator"""
    global db, ProgressEntry, LabResult, WorkoutLog, MedicationLog, ChartGenerator
    db = database
    ProgressEntry = models.get('ProgressEntry')
    LabResult = models.get('LabResult')
    WorkoutLog = models.get('WorkoutLog')
    MedicationLog = models.get('MedicationLog')
    ChartGenerator = chart_gen

@charts_bp.route('/progress/<int:patient_id>/<string:metric_name>', methods=['GET'])
def get_progress_chart(patient_id, metric_name):
    """Generate progress chart for a specific metric"""
    try:
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        profile_id = request.args.get('profile_id', type=int)
        chart_type = request.args.get('chart_type', 'line')
        
        # Query progress entries
        query = ProgressEntry.query.filter_by(patient_id=patient_id)
        
        if profile_id:
            query = query.filter_by(profile_id=profile_id)
        if start_date:
            query = query.filter(ProgressEntry.entry_date >= datetime.fromisoformat(start_date))
        if end_date:
            query = query.filter(ProgressEntry.entry_date <= datetime.fromisoformat(end_date))
        
        entries = query.order_by(ProgressEntry.entry_date).all()
        
        # Extract metric data
        data = []
        for entry in entries:
            if entry.metric_data and metric_name in entry.metric_data:
                data.append({
                    'date': entry.entry_date.isoformat(),
                    'value': entry.metric_data[metric_name]
                })
        
        if not data:
            return jsonify({
                'success': False,
                'error': 'No data found for this metric'
            }), 404
        
        # Generate chart
        chart_gen = ChartGenerator()
        
        if chart_type == 'line':
            chart_image = chart_gen.generate_line_chart(
                data=data,
                metric_name=metric_name,
                title=f'{metric_name} Progress'
            )
        elif chart_type == 'bar':
            chart_image = chart_gen.generate_bar_chart(
                data=data,
                metric_name=metric_name,
                title=f'{metric_name} Comparison'
            )
        else:
            return jsonify({
                'success': False,
                'error': 'Invalid chart type'
            }), 400
        
        return jsonify({
            'success': True,
            'metric_name': metric_name,
            'chart_type': chart_type,
            'data_points': len(data),
            'chart_image': chart_image
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@charts_bp.route('/weight-loss/<int:patient_id>', methods=['GET'])
def get_weight_loss_chart(patient_id):
    """Generate weight loss progress chart"""
    try:
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        starting_weight = request.args.get('starting_weight', type=float)
        goal_weight = request.args.get('goal_weight', type=float)
        
        # Query weight entries
        query = ProgressEntry.query.filter_by(patient_id=patient_id)
        
        if start_date:
            query = query.filter(ProgressEntry.entry_date >= datetime.fromisoformat(start_date))
        if end_date:
            query = query.filter(ProgressEntry.entry_date <= datetime.fromisoformat(end_date))
        
        entries = query.order_by(ProgressEntry.entry_date).all()
        
        # Extract weight data
        data = []
        for entry in entries:
            if entry.metric_data and 'weight' in entry.metric_data:
                data.append({
                    'date': entry.entry_date.isoformat(),
                    'value': entry.metric_data['weight']
                })
        
        if not data:
            return jsonify({
                'success': False,
                'error': 'No weight data found'
            }), 404
        
        # Use first weight as starting weight if not provided
        if not starting_weight:
            starting_weight = data[0]['value']
        
        # Use reasonable goal if not provided
        if not goal_weight:
            goal_weight = starting_weight * 0.9  # 10% reduction as default goal
        
        # Generate chart
        chart_gen = ChartGenerator()
        chart_image = chart_gen.generate_weight_loss_chart(
            data=data,
            starting_weight=starting_weight,
            goal_weight=goal_weight
        )
        
        return jsonify({
            'success': True,
            'starting_weight': starting_weight,
            'current_weight': data[-1]['value'],
            'goal_weight': goal_weight,
            'total_loss': starting_weight - data[-1]['value'],
            'remaining_loss': data[-1]['value'] - goal_weight,
            'data_points': len(data),
            'chart_image': chart_image
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@charts_bp.route('/labs/<int:patient_id>', methods=['GET'])
def get_lab_results_chart(patient_id):
    """Generate lab results chart"""
    try:
        test_names = request.args.getlist('test_names')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        if not test_names:
            return jsonify({
                'success': False,
                'error': 'At least one test name is required'
            }), 400
        
        # Query lab results
        query = LabResult.query.filter_by(patient_id=patient_id)
        
        if start_date:
            query = query.filter(LabResult.test_date >= datetime.fromisoformat(start_date).date())
        if end_date:
            query = query.filter(LabResult.test_date <= datetime.fromisoformat(end_date).date())
        
        labs = query.order_by(LabResult.test_date).all()
        
        # Organize data by test name
        lab_data = {test_name: [] for test_name in test_names}
        normal_ranges = {}
        
        for lab in labs:
            if lab.test_name in test_names and lab.results:
                # Assuming results is a dict with 'value' key
                value = lab.results.get('value')
                if value is not None:
                    lab_data[lab.test_name].append({
                        'date': lab.test_date.isoformat(),
                        'value': value
                    })
                
                # Extract normal range if available
                if lab.test_name not in normal_ranges and lab.results.get('normal_range'):
                    normal_ranges[lab.test_name] = tuple(lab.results['normal_range'])
        
        # Remove empty test names
        lab_data = {k: v for k, v in lab_data.items() if v}
        
        if not lab_data:
            return jsonify({
                'success': False,
                'error': 'No lab data found for specified tests'
            }), 404
        
        # Generate chart
        chart_gen = ChartGenerator()
        chart_image = chart_gen.generate_lab_results_chart(
            lab_data=lab_data,
            normal_ranges=normal_ranges
        )
        
        return jsonify({
            'success': True,
            'test_names': list(lab_data.keys()),
            'chart_image': chart_image
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@charts_bp.route('/medication-adherence/<int:patient_id>', methods=['GET'])
def get_medication_adherence_chart(patient_id):
    """Generate medication adherence chart"""
    try:
        days = request.args.get('days', 30, type=int)
        medication_id = request.args.get('medication_id', type=int)
        
        start_date = datetime.utcnow() - timedelta(days=days)
        
        # Query medication logs
        query = MedicationLog.query.filter(
            MedicationLog.patient_id == patient_id,
            MedicationLog.scheduled_time >= start_date
        )
        
        if medication_id:
            query = query.filter_by(medication_id=medication_id)
        
        logs = query.order_by(MedicationLog.scheduled_time).all()
        
        if not logs:
            return jsonify({
                'success': False,
                'error': 'No medication logs found'
            }), 404
        
        # Prepare data
        data = []
        for log in logs:
            data.append({
                'date': log.scheduled_time.isoformat(),
                'was_taken': log.was_taken
            })
        
        # Calculate adherence rate
        total_doses = len(data)
        taken_doses = sum(1 for d in data if d['was_taken'])
        adherence_rate = (taken_doses / total_doses * 100) if total_doses > 0 else 0
        
        # Generate chart
        chart_gen = ChartGenerator()
        chart_image = chart_gen.generate_medication_adherence_chart(
            adherence_data=data,
            period_days=days
        )
        
        return jsonify({
            'success': True,
            'period_days': days,
            'total_doses': total_doses,
            'taken_doses': taken_doses,
            'adherence_rate': round(adherence_rate, 1),
            'chart_image': chart_image
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@charts_bp.route('/workouts/<int:patient_id>', methods=['GET'])
def get_workout_chart(patient_id):
    """Generate workout summary chart"""
    try:
        days = request.args.get('days', 30, type=int)
        workout_type = request.args.get('workout_type')
        
        start_date = datetime.utcnow() - timedelta(days=days)
        
        # Query workouts
        query = WorkoutLog.query.filter(
            WorkoutLog.patient_id == patient_id,
            WorkoutLog.workout_date >= start_date
        )
        
        if workout_type:
            query = query.filter_by(workout_type=workout_type)
        
        workouts = query.order_by(WorkoutLog.workout_date).all()
        
        if not workouts:
            return jsonify({
                'success': False,
                'error': 'No workout data found'
            }), 404
        
        # Prepare data
        data = []
        total_duration = 0
        total_calories = 0
        
        for workout in workouts:
            data.append({
                'date': workout.workout_date.isoformat(),
                'duration_minutes': workout.duration_minutes or 0,
                'calories_burned': workout.calories_burned or 0
            })
            total_duration += workout.duration_minutes or 0
            total_calories += workout.calories_burned or 0
        
        # Generate chart
        chart_gen = ChartGenerator()
        chart_image = chart_gen.generate_workout_summary_chart(workout_data=data)
        
        return jsonify({
            'success': True,
            'period_days': days,
            'total_workouts': len(workouts),
            'total_duration_minutes': total_duration,
            'total_calories_burned': total_calories,
            'avg_duration_minutes': round(total_duration / len(workouts), 1) if workouts else 0,
            'avg_calories_per_workout': round(total_calories / len(workouts), 1) if workouts else 0,
            'chart_image': chart_image
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@charts_bp.route('/multi-metric/<int:patient_id>', methods=['GET'])
def get_multi_metric_chart(patient_id):
    """Generate chart with multiple metrics"""
    try:
        metric_names = request.args.getlist('metrics')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        profile_id = request.args.get('profile_id', type=int)
        
        if not metric_names:
            return jsonify({
                'success': False,
                'error': 'At least one metric is required'
            }), 400
        
        # Query progress entries
        query = ProgressEntry.query.filter_by(patient_id=patient_id)
        
        if profile_id:
            query = query.filter_by(profile_id=profile_id)
        if start_date:
            query = query.filter(ProgressEntry.entry_date >= datetime.fromisoformat(start_date))
        if end_date:
            query = query.filter(ProgressEntry.entry_date <= datetime.fromisoformat(end_date))
        
        entries = query.order_by(ProgressEntry.entry_date).all()
        
        # Extract data for each metric
        datasets = {metric: [] for metric in metric_names}
        
        for entry in entries:
            if entry.metric_data:
                for metric in metric_names:
                    if metric in entry.metric_data:
                        datasets[metric].append({
                            'date': entry.entry_date.isoformat(),
                            'value': entry.metric_data[metric]
                        })
        
        # Remove empty metrics
        datasets = {k: v for k, v in datasets.items() if v}
        
        if not datasets:
            return jsonify({
                'success': False,
                'error': 'No data found for specified metrics'
            }), 404
        
        # Generate chart
        chart_gen = ChartGenerator()
        chart_image = chart_gen.generate_multi_metric_chart(
            datasets=datasets,
            title='Multiple Metrics Progress'
        )
        
        return jsonify({
            'success': True,
            'metrics': list(datasets.keys()),
            'chart_image': chart_image
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

