"""Chart generation service for patient progress visualization"""
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime, timedelta
import io
import base64
import numpy as np
from typing import List, Dict, Any, Optional

class ChartGenerator:
    """Generate various types of charts for patient progress tracking"""
    
    def __init__(self):
        """Initialize chart generator with default styling"""
        plt.style.use('seaborn-v0_8-darkgrid')
        self.colors = {
            'primary': '#4A90E2',
            'secondary': '#50C878',
            'warning': '#F5A623',
            'danger': '#E74C3C',
            'info': '#9B59B6',
            'success': '#27AE60'
        }
    
    def generate_line_chart(self, 
                           data: List[Dict[str, Any]], 
                           metric_name: str,
                           title: str = None,
                           ylabel: str = None,
                           normal_range: Optional[tuple] = None,
                           target_value: Optional[float] = None) -> str:
        """
        Generate a line chart for tracking a metric over time
        
        Args:
            data: List of dicts with 'date' and 'value' keys
            metric_name: Name of the metric being tracked
            title: Chart title
            ylabel: Y-axis label
            normal_range: Tuple of (min, max) for normal range shading
            target_value: Target value to show as horizontal line
            
        Returns:
            Base64 encoded PNG image
        """
        if not data:
            return self._generate_no_data_chart()
        
        fig, ax = plt.subplots(figsize=(12, 6))
        
        # Parse dates and values
        dates = [datetime.fromisoformat(d['date']) if isinstance(d['date'], str) else d['date'] for d in data]
        values = [float(d['value']) for d in data]
        
        # Plot main line
        ax.plot(dates, values, marker='o', linewidth=2, markersize=6, 
                color=self.colors['primary'], label=metric_name)
        
        # Add normal range shading if provided
        if normal_range:
            ax.axhspan(normal_range[0], normal_range[1], alpha=0.2, 
                      color=self.colors['success'], label='Normal Range')
        
        # Add target line if provided
        if target_value:
            ax.axhline(y=target_value, color=self.colors['warning'], 
                      linestyle='--', linewidth=2, label='Target')
        
        # Formatting
        ax.set_xlabel('Date', fontsize=12, fontweight='bold')
        ax.set_ylabel(ylabel or metric_name, fontsize=12, fontweight='bold')
        ax.set_title(title or f'{metric_name} Progress Over Time', 
                    fontsize=14, fontweight='bold', pad=20)
        
        # Format x-axis dates
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%m/%d/%Y'))
        ax.xaxis.set_major_locator(mdates.AutoDateLocator())
        plt.xticks(rotation=45, ha='right')
        
        # Add grid
        ax.grid(True, alpha=0.3)
        
        # Add legend
        ax.legend(loc='best', framealpha=0.9)
        
        # Tight layout
        plt.tight_layout()
        
        # Convert to base64
        return self._fig_to_base64(fig)
    
    def generate_bar_chart(self,
                          data: List[Dict[str, Any]],
                          metric_name: str,
                          title: str = None,
                          ylabel: str = None) -> str:
        """
        Generate a bar chart for discrete measurements
        
        Args:
            data: List of dicts with 'date' and 'value' keys
            metric_name: Name of the metric
            title: Chart title
            ylabel: Y-axis label
            
        Returns:
            Base64 encoded PNG image
        """
        if not data:
            return self._generate_no_data_chart()
        
        fig, ax = plt.subplots(figsize=(12, 6))
        
        # Parse dates and values
        dates = [datetime.fromisoformat(d['date']) if isinstance(d['date'], str) else d['date'] for d in data]
        values = [float(d['value']) for d in data]
        
        # Create bar chart
        bars = ax.bar(dates, values, color=self.colors['primary'], alpha=0.7, edgecolor='black')
        
        # Color bars based on trend
        if len(values) > 1:
            for i, bar in enumerate(bars):
                if i > 0 and values[i] > values[i-1]:
                    bar.set_color(self.colors['success'])
                elif i > 0 and values[i] < values[i-1]:
                    bar.set_color(self.colors['danger'])
        
        # Formatting
        ax.set_xlabel('Date', fontsize=12, fontweight='bold')
        ax.set_ylabel(ylabel or metric_name, fontsize=12, fontweight='bold')
        ax.set_title(title or f'{metric_name} Comparison', 
                    fontsize=14, fontweight='bold', pad=20)
        
        # Format x-axis dates
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%m/%d/%Y'))
        plt.xticks(rotation=45, ha='right')
        
        # Add grid
        ax.grid(True, alpha=0.3, axis='y')
        
        # Tight layout
        plt.tight_layout()
        
        return self._fig_to_base64(fig)
    
    def generate_multi_metric_chart(self,
                                   datasets: Dict[str, List[Dict[str, Any]]],
                                   title: str = None) -> str:
        """
        Generate a chart with multiple metrics on the same timeline
        
        Args:
            datasets: Dict mapping metric names to their data lists
            title: Chart title
            
        Returns:
            Base64 encoded PNG image
        """
        if not datasets:
            return self._generate_no_data_chart()
        
        fig, ax = plt.subplots(figsize=(14, 7))
        
        colors = list(self.colors.values())
        
        for idx, (metric_name, data) in enumerate(datasets.items()):
            if not data:
                continue
            
            dates = [datetime.fromisoformat(d['date']) if isinstance(d['date'], str) else d['date'] for d in data]
            values = [float(d['value']) for d in data]
            
            color = colors[idx % len(colors)]
            ax.plot(dates, values, marker='o', linewidth=2, markersize=5,
                   color=color, label=metric_name, alpha=0.8)
        
        # Formatting
        ax.set_xlabel('Date', fontsize=12, fontweight='bold')
        ax.set_ylabel('Values', fontsize=12, fontweight='bold')
        ax.set_title(title or 'Multiple Metrics Progress', 
                    fontsize=14, fontweight='bold', pad=20)
        
        # Format x-axis dates
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%m/%d/%Y'))
        ax.xaxis.set_major_locator(mdates.AutoDateLocator())
        plt.xticks(rotation=45, ha='right')
        
        # Add grid
        ax.grid(True, alpha=0.3)
        
        # Add legend
        ax.legend(loc='best', framealpha=0.9, ncol=2)
        
        # Tight layout
        plt.tight_layout()
        
        return self._fig_to_base64(fig)
    
    def generate_weight_loss_chart(self,
                                   data: List[Dict[str, Any]],
                                   starting_weight: float,
                                   goal_weight: float) -> str:
        """
        Generate specialized weight loss progress chart
        
        Args:
            data: List of weight measurements with dates
            starting_weight: Initial weight
            goal_weight: Target weight
            
        Returns:
            Base64 encoded PNG image
        """
        if not data:
            return self._generate_no_data_chart()
        
        fig, ax = plt.subplots(figsize=(12, 7))
        
        # Parse data
        dates = [datetime.fromisoformat(d['date']) if isinstance(d['date'], str) else d['date'] for d in data]
        weights = [float(d['value']) for d in data]
        
        # Plot weight line
        ax.plot(dates, weights, marker='o', linewidth=3, markersize=8,
               color=self.colors['primary'], label='Current Weight', zorder=3)
        
        # Add goal line
        ax.axhline(y=goal_weight, color=self.colors['success'], 
                  linestyle='--', linewidth=2, label='Goal Weight', zorder=2)
        
        # Add starting weight line
        ax.axhline(y=starting_weight, color=self.colors['info'], 
                  linestyle=':', linewidth=2, label='Starting Weight', alpha=0.7, zorder=1)
        
        # Fill area between current and goal
        ax.fill_between(dates, weights, goal_weight, 
                       where=[w > goal_weight for w in weights],
                       alpha=0.2, color=self.colors['warning'], label='To Goal')
        
        # Calculate and display total loss
        total_loss = starting_weight - weights[-1]
        remaining_loss = weights[-1] - goal_weight
        
        # Add text annotation
        textstr = f'Total Loss: {total_loss:.1f} lbs\nRemaining: {remaining_loss:.1f} lbs'
        props = dict(boxstyle='round', facecolor='wheat', alpha=0.8)
        ax.text(0.02, 0.98, textstr, transform=ax.transAxes, fontsize=11,
               verticalalignment='top', bbox=props)
        
        # Formatting
        ax.set_xlabel('Date', fontsize=12, fontweight='bold')
        ax.set_ylabel('Weight (lbs)', fontsize=12, fontweight='bold')
        ax.set_title('Weight Loss Progress', fontsize=14, fontweight='bold', pad=20)
        
        # Format x-axis dates
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%m/%d/%Y'))
        ax.xaxis.set_major_locator(mdates.AutoDateLocator())
        plt.xticks(rotation=45, ha='right')
        
        # Add grid
        ax.grid(True, alpha=0.3)
        
        # Add legend
        ax.legend(loc='upper right', framealpha=0.9)
        
        # Tight layout
        plt.tight_layout()
        
        return self._fig_to_base64(fig)
    
    def generate_lab_results_chart(self,
                                   lab_data: Dict[str, List[Dict[str, Any]]],
                                   normal_ranges: Dict[str, tuple]) -> str:
        """
        Generate chart for lab results with normal ranges
        
        Args:
            lab_data: Dict mapping test names to their results over time
            normal_ranges: Dict mapping test names to (min, max) tuples
            
        Returns:
            Base64 encoded PNG image
        """
        if not lab_data:
            return self._generate_no_data_chart()
        
        num_tests = len(lab_data)
        fig, axes = plt.subplots(num_tests, 1, figsize=(12, 4 * num_tests))
        
        if num_tests == 1:
            axes = [axes]
        
        colors = list(self.colors.values())
        
        for idx, (test_name, data) in enumerate(lab_data.items()):
            ax = axes[idx]
            
            if not data:
                continue
            
            dates = [datetime.fromisoformat(d['date']) if isinstance(d['date'], str) else d['date'] for d in data]
            values = [float(d['value']) for d in data]
            
            # Plot test results
            color = colors[idx % len(colors)]
            ax.plot(dates, values, marker='o', linewidth=2, markersize=6,
                   color=color, label=test_name)
            
            # Add normal range if available
            if test_name in normal_ranges:
                min_val, max_val = normal_ranges[test_name]
                ax.axhspan(min_val, max_val, alpha=0.2, 
                          color=self.colors['success'], label='Normal Range')
                
                # Mark out-of-range values
                for date, value in zip(dates, values):
                    if value < min_val or value > max_val:
                        ax.plot(date, value, 'r*', markersize=15, zorder=5)
            
            # Formatting
            ax.set_ylabel(test_name, fontsize=11, fontweight='bold')
            ax.xaxis.set_major_formatter(mdates.DateFormatter('%m/%d/%Y'))
            plt.setp(ax.xaxis.get_majorticklabels(), rotation=45, ha='right')
            ax.grid(True, alpha=0.3)
            ax.legend(loc='best', framealpha=0.9)
        
        axes[0].set_title('Lab Results Over Time', fontsize=14, fontweight='bold', pad=20)
        axes[-1].set_xlabel('Date', fontsize=12, fontweight='bold')
        
        plt.tight_layout()
        
        return self._fig_to_base64(fig)
    
    def generate_medication_adherence_chart(self,
                                           adherence_data: List[Dict[str, Any]],
                                           period_days: int = 30) -> str:
        """
        Generate medication adherence chart
        
        Args:
            adherence_data: List of medication logs with dates and taken status
            period_days: Number of days to display
            
        Returns:
            Base64 encoded PNG image
        """
        if not adherence_data:
            return self._generate_no_data_chart()
        
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8))
        
        # Parse data
        dates = [datetime.fromisoformat(d['date']) if isinstance(d['date'], str) else d['date'] for d in adherence_data]
        taken = [1 if d['was_taken'] else 0 for d in adherence_data]
        
        # Chart 1: Daily adherence
        colors_taken = [self.colors['success'] if t else self.colors['danger'] for t in taken]
        ax1.bar(dates, [1]*len(dates), color=colors_taken, alpha=0.7, edgecolor='black')
        ax1.set_ylabel('Medication Taken', fontsize=11, fontweight='bold')
        ax1.set_title('Daily Medication Adherence', fontsize=14, fontweight='bold', pad=20)
        ax1.set_yticks([0, 1])
        ax1.set_yticklabels(['No', 'Yes'])
        ax1.xaxis.set_major_formatter(mdates.DateFormatter('%m/%d'))
        plt.setp(ax1.xaxis.get_majorticklabels(), rotation=45, ha='right')
        ax1.grid(True, alpha=0.3, axis='x')
        
        # Chart 2: Adherence rate over time (rolling average)
        if len(taken) >= 7:
            window_size = 7
            adherence_rate = []
            rate_dates = []
            
            for i in range(window_size - 1, len(taken)):
                window = taken[i-window_size+1:i+1]
                rate = sum(window) / len(window) * 100
                adherence_rate.append(rate)
                rate_dates.append(dates[i])
            
            ax2.plot(rate_dates, adherence_rate, marker='o', linewidth=2, 
                    markersize=6, color=self.colors['primary'])
            ax2.axhline(y=80, color=self.colors['warning'], linestyle='--', 
                       linewidth=2, label='80% Target', alpha=0.7)
            ax2.fill_between(rate_dates, adherence_rate, 80, 
                            where=[r >= 80 for r in adherence_rate],
                            alpha=0.2, color=self.colors['success'])
            ax2.set_ylabel('Adherence Rate (%)', fontsize=11, fontweight='bold')
            ax2.set_xlabel('Date', fontsize=11, fontweight='bold')
            ax2.set_title('7-Day Rolling Adherence Rate', fontsize=13, fontweight='bold')
            ax2.xaxis.set_major_formatter(mdates.DateFormatter('%m/%d'))
            plt.setp(ax2.xaxis.get_majorticklabels(), rotation=45, ha='right')
            ax2.grid(True, alpha=0.3)
            ax2.legend(loc='best')
            ax2.set_ylim([0, 105])
        
        plt.tight_layout()
        
        return self._fig_to_base64(fig)
    
    def generate_workout_summary_chart(self,
                                      workout_data: List[Dict[str, Any]]) -> str:
        """
        Generate workout summary chart with duration and calories
        
        Args:
            workout_data: List of workout logs
            
        Returns:
            Base64 encoded PNG image
        """
        if not workout_data:
            return self._generate_no_data_chart()
        
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8))
        
        # Parse data
        dates = [datetime.fromisoformat(d['date']) if isinstance(d['date'], str) else d['date'] for d in workout_data]
        durations = [d.get('duration_minutes', 0) for d in workout_data]
        calories = [d.get('calories_burned', 0) for d in workout_data]
        
        # Chart 1: Workout duration
        ax1.bar(dates, durations, color=self.colors['primary'], alpha=0.7, edgecolor='black')
        ax1.set_ylabel('Duration (minutes)', fontsize=11, fontweight='bold')
        ax1.set_title('Workout Duration', fontsize=14, fontweight='bold', pad=20)
        ax1.xaxis.set_major_formatter(mdates.DateFormatter('%m/%d'))
        plt.setp(ax1.xaxis.get_majorticklabels(), rotation=45, ha='right')
        ax1.grid(True, alpha=0.3, axis='y')
        
        # Chart 2: Calories burned
        ax2.bar(dates, calories, color=self.colors['warning'], alpha=0.7, edgecolor='black')
        ax2.set_ylabel('Calories Burned', fontsize=11, fontweight='bold')
        ax2.set_xlabel('Date', fontsize=11, fontweight='bold')
        ax2.set_title('Calories Burned', fontsize=13, fontweight='bold')
        ax2.xaxis.set_major_formatter(mdates.DateFormatter('%m/%d'))
        plt.setp(ax2.xaxis.get_majorticklabels(), rotation=45, ha='right')
        ax2.grid(True, alpha=0.3, axis='y')
        
        plt.tight_layout()
        
        return self._fig_to_base64(fig)
    
    def _fig_to_base64(self, fig) -> str:
        """Convert matplotlib figure to base64 encoded PNG"""
        buf = io.BytesIO()
        fig.savefig(buf, format='png', dpi=100, bbox_inches='tight')
        buf.seek(0)
        img_base64 = base64.b64encode(buf.read()).decode('utf-8')
        plt.close(fig)
        return f'data:image/png;base64,{img_base64}'
    
    def _generate_no_data_chart(self) -> str:
        """Generate a placeholder chart when no data is available"""
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.text(0.5, 0.5, 'No Data Available', 
               ha='center', va='center', fontsize=20, color='gray')
        ax.set_xlim([0, 1])
        ax.set_ylim([0, 1])
        ax.axis('off')
        return self._fig_to_base64(fig)

