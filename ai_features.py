# fitbot_ai_features.py

import numpy as np
from typing import List, Dict, Tuple
import random

# Import classes from fitbot.py
from fitbot import FitBot, WorkoutType

class FitBotAI:
    """Advanced AI features for FitBot"""
    
    def __init__(self):
        self.exercise_difficulty_map = self._create_difficulty_map()
    
    def _create_difficulty_map(self) -> Dict:
        """Create difficulty ratings for exercises"""
        return {
            "Push-ups": 3,
            "Diamond Push-ups": 5,
            "One-arm Push-ups": 9,
            "Bodyweight Squats": 2,
            "Jump Squats": 4,
            "Pistol Squats": 8,
            "Plank": 3,
            "Burpees": 6,
            "Muscle-ups": 10,
        }
    
    def calculate_workout_intensity(self, exercises: List[Dict]) -> float:
        """Calculate overall workout intensity score (0-10)"""
        total_difficulty = 0
        count = 0
        
        for exercise in exercises:
            name = exercise.get('name', '')
            difficulty = self.exercise_difficulty_map.get(name, 5)
            
            # Adjust for sets and reps
            if 'sets' in exercise:
                difficulty *= (exercise['sets'] / 3)
            
            total_difficulty += difficulty
            count += 1
        
        return min(10, total_difficulty / max(1, count))
    
    def adaptive_difficulty_adjustment(self, user_performance: Dict) -> str:
        """Adjust difficulty based on user performance"""
        completion_rate = user_performance.get('completion_rate', 0)
        perceived_difficulty = user_performance.get('perceived_difficulty', 5)
        
        if completion_rate > 0.95 and perceived_difficulty < 7:
            return "increase"
        elif completion_rate < 0.7 or perceived_difficulty > 8:
            return "decrease"
        else:
            return "maintain"
    
    def predict_calories_burned(self, weight_kg: float, duration_min: int, 
                               intensity: float) -> int:
        """Predict calories burned using MET formula"""
        # MET values based on intensity (0-10 scale)
        met_value = 3 + (intensity * 1.2)
        
        # Calories = METs × weight(kg) × time(hours)
        calories = met_value * weight_kg * (duration_min / 60)
        
        return int(calories)
    
    def generate_recovery_recommendation(self, workout_history: List[Dict]) -> Dict:
        """Generate recovery recommendations based on workout history"""
        if not workout_history:
            return {
                "rest_days_needed": 0,
                "recommendation": "Ready for your first workout!"
            }
        
        # Analyze last 7 days
        recent_workouts = workout_history[-7:]
        intensity_scores = []
        
        for workout in recent_workouts:
            exercises = workout.get('exercises', [])
            intensity = self.calculate_workout_intensity(exercises)
            intensity_scores.append(intensity)
        
        avg_intensity = np.mean(intensity_scores) if intensity_scores else 0
        workout_count = len(recent_workouts)
        
        if workout_count >= 5 and avg_intensity > 7:
            return {
                "rest_days_needed": 2,
                "recommendation": "High training load detected. Take 1-2 rest days for recovery.",
                "recovery_activities": ["Light yoga", "Walking", "Stretching", "Foam rolling"]
            }
        elif workout_count >= 3 and avg_intensity > 5:
            return {
                "rest_days_needed": 1,
                "recommendation": "Good training consistency! Consider an active recovery day.",
                "recovery_activities": ["Swimming", "Cycling", "Yoga", "Light jogging"]
            }
        else:
            return {
                "rest_days_needed": 0,
                "recommendation": "You're well-rested and ready for an intense workout!",
                "recovery_activities": []
            }
    
    def personalized_nutrition_tips(self, goals: List[str], workout_type: str) -> List[str]:
        """Generate personalized nutrition tips based on goals and workout"""
        tips = []
        
        # Base tips
        tips.append("💧 Drink 2-3 liters of water throughout the day")
        
        # Goal-specific tips
        if "Build muscle" in goals:
            tips.extend([
                "🥩 Consume 1.6-2.2g of protein per kg of body weight",
                "🍌 Eat a banana with peanut butter 30 min before workout",
                "🥛 Have a protein shake within 30 min after workout"
            ])
        
        if "Lose weight" in goals or "Lose" in str(goals):
            tips.extend([
                "🥗 Create a moderate caloric deficit (300-500 calories)",
                "🍎 Choose whole foods over processed options",
                "⏰ Consider intermittent fasting (consult a professional first)"
            ])
        
        if "Improve endurance" in goals:
            tips.extend([
                "🍝 Increase complex carbohydrate intake",
                "🥜 Include healthy fats for sustained energy",
                "🍊 Consume vitamin C for recovery"
            ])
        
        # Workout-specific tips
        if workout_type == "strength":
            tips.append("💪 Consume creatine monohydrate for strength gains (5g daily)")
        elif workout_type == "cardio":
            tips.append("🏃 Replenish electrolytes after intense cardio sessions")
        
        return tips[:5]  # Return top 5 most relevant tips

class ProgressTracker:
    """Track and visualize user progress"""
    
    @staticmethod
    def calculate_progress_score(initial_stats: Dict, current_stats: Dict) -> Dict:
        """Calculate progress across different metrics"""
        progress = {}
        
        # Weight progress
        if initial_stats.get('weight') and current_stats.get('weight'):
            weight_change = current_stats['weight'] - initial_stats['weight']
            progress['weight_change'] = weight_change
            progress['weight_change_percent'] = (weight_change / initial_stats['weight']) * 100
        
        # Workout consistency
        if current_stats.get('total_workouts'):
            days_since_start = max(1, current_stats.get('days_active', 30))
            progress['consistency_score'] = (current_stats['total_workouts'] / days_since_start) * 100
        
        # Endurance improvement (based on workout duration)
        if initial_stats.get('avg_duration') and current_stats.get('avg_duration'):
            duration_improvement = current_stats['avg_duration'] - initial_stats['avg_duration']
            progress['endurance_improvement'] = duration_improvement
        
        return progress
    
    @staticmethod
    def generate_progress_report(progress: Dict) -> str:
        """Generate a text-based progress report"""
        report = "📊 PROGRESS REPORT\n"
        report += "=" * 40 + "\n\n"
        
        if 'weight_change' in progress:
            emoji = "📉" if progress['weight_change'] < 0 else "📈"
            report += f"{emoji} Weight Change: {progress['weight_change']:.1f}kg "
            report += f"({progress['weight_change_percent']:.1f}%)\n"
        
        if 'consistency_score' in progress:
            score = progress['consistency_score']
            if score > 70:
                emoji = "🌟"
                rating = "Excellent"
            elif score > 50:
                emoji = "✨"
                rating = "Good"
            else:
                emoji = "💪"
                rating = "Keep pushing"
            
            report += f"{emoji} Consistency: {rating} ({score:.0f}%)\n"
        
        if 'endurance_improvement' in progress:
            report += f"⏱️ Endurance: +{progress['endurance_improvement']:.0f} min average\n"
        
        report += "\n" + "=" * 40
        
        return report

# Integration example
def create_smart_workout_plan(fitbot: FitBot, ai: FitBotAI, user_id: int, 
                            week_number: int) -> List[Dict]:
    """Create a weekly workout plan with AI optimization"""
    user = fitbot.get_user_profile(user_id)
    stats = fitbot.get_user_stats(user_id)
    
    # Weekly workout schedule
    schedule = []
    workout_types = [
        WorkoutType.STRENGTH,
        WorkoutType.CARDIO,
        WorkoutType.STRENGTH,
        WorkoutType.HIIT,
        WorkoutType.FLEXIBILITY,
        WorkoutType.CARDIO
    ]
    
    for day, workout_type in enumerate(workout_types, 1):
        if day in [3, 6]:  # Rest days
            schedule.append({
                "day": day,
                "type": "Rest Day",
                "activities": ["Light stretching", "Walking", "Foam rolling"]
            })
        else:
            workout = fitbot.generate_workout(user_id, workout_type)
            intensity = ai.calculate_workout_intensity(workout['main_exercises'])
            calories = ai.predict_calories_burned(
                user['weight'], 
                workout['duration'], 
                intensity
            )
            
            schedule.append({
                "day": day,
                "workout": workout,
                "estimated_calories": calories,
                "intensity": round(intensity, 1),
                "nutrition_tips": ai.personalized_nutrition_tips(
                    user['goals'], 
                    workout_type.value
                )
            })
    
    return schedule
