import random
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from enum import Enum
import sqlite3

class FitnessLevel(Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    EXPERT = "expert"

class WorkoutType(Enum):
    STRENGTH = "strength"
    CARDIO = "cardio"
    FLEXIBILITY = "flexibility"
    HIIT = "hiit"
    YOGA = "yoga"
    FULL_BODY = "full_body"

class FitBot:
    """AI Personal Workout Coach"""
    
    def __init__(self, db_path="fitbot.db"):
        self.db_path = db_path
        self.init_database()
        self.exercises = self._load_exercises()
        
    def init_database(self):
        """Initialize SQLite database for user data and workout history"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # User profile table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                age INTEGER,
                weight REAL,
                height REAL,
                fitness_level TEXT,
                goals TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Workout history table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS workout_history (
                workout_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                workout_type TEXT,
                duration INTEGER,
                calories_burned INTEGER,
                exercises TEXT,
                completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (user_id)
            )
        ''')
        
        # Progress tracking table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS progress (
                progress_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                metric_type TEXT,
                value REAL,
                recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (user_id)
            )
        ''')
        
        # Water intake tracking table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS water_intake (
                water_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                amount_ml INTEGER,
                recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (user_id)
            )
        ''')
        
        # Fasting tracking table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS fasting_log (
                fasting_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                start_time TIMESTAMP,
                end_time TIMESTAMP,
                duration_hours REAL,
                notes TEXT,
                recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (user_id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def _load_exercises(self) -> Dict:
        """Load exercise database"""
        return {
            WorkoutType.STRENGTH: {
                FitnessLevel.BEGINNER: [
                    {"name": "Push-ups", "sets": 3, "reps": "8-10", "rest": 60},
                    {"name": "Bodyweight Squats", "sets": 3, "reps": "10-12", "rest": 60},
                    {"name": "Plank", "sets": 3, "duration": "20-30s", "rest": 45},
                    {"name": "Lunges", "sets": 3, "reps": "8-10 each leg", "rest": 60},
                    {"name": "Wall Sits", "sets": 3, "duration": "20-30s", "rest": 60},
                ],
                FitnessLevel.INTERMEDIATE: [
                    {"name": "Diamond Push-ups", "sets": 4, "reps": "10-12", "rest": 45},
                    {"name": "Jump Squats", "sets": 4, "reps": "12-15", "rest": 45},
                    {"name": "Pike Push-ups", "sets": 3, "reps": "10-12", "rest": 45},
                    {"name": "Bulgarian Split Squats", "sets": 3, "reps": "10-12 each leg", "rest": 45},
                    {"name": "Plank to Push-up", "sets": 3, "reps": "10-12", "rest": 60},
                ],
                FitnessLevel.ADVANCED: [
                    {"name": "One-arm Push-ups", "sets": 4, "reps": "5-8 each arm", "rest": 60},
                    {"name": "Pistol Squats", "sets": 4, "reps": "8-10 each leg", "rest": 60},
                    {"name": "Handstand Push-ups", "sets": 3, "reps": "5-8", "rest": 90},
                    {"name": "Muscle-ups", "sets": 3, "reps": "5-8", "rest": 90},
                    {"name": "Dragon Flags", "sets": 3, "reps": "8-10", "rest": 60},
                ],
            },
            WorkoutType.CARDIO: {
                FitnessLevel.BEGINNER: [
                    {"name": "Jumping Jacks", "duration": "30s", "rest": 30},
                    {"name": "High Knees", "duration": "30s", "rest": 30},
                    {"name": "Butt Kicks", "duration": "30s", "rest": 30},
                    {"name": "Mountain Climbers", "duration": "20s", "rest": 40},
                    {"name": "Step-ups", "duration": "30s", "rest": 30},
                ],
                FitnessLevel.INTERMEDIATE: [
                    {"name": "Burpees", "sets": 4, "reps": "10-12", "rest": 45},
                    {"name": "Box Jumps", "sets": 4, "reps": "10-12", "rest": 45},
                    {"name": "Sprint Intervals", "duration": "30s sprint, 30s rest", "rounds": 8},
                    {"name": "Jump Rope", "duration": "60s", "rest": 30, "rounds": 5},
                    {"name": "Bear Crawls", "duration": "30s", "rest": 30, "rounds": 4},
                ],
            },
            WorkoutType.HIIT: {
                FitnessLevel.INTERMEDIATE: [
                    {"name": "Burpee Box Jumps", "duration": "45s", "rest": 15},
                    {"name": "Battle Ropes", "duration": "30s", "rest": 30},
                    {"name": "Kettlebell Swings", "duration": "40s", "rest": 20},
                    {"name": "Medicine Ball Slams", "duration": "30s", "rest": 30},
                    {"name": "Rowing Sprints", "duration": "45s", "rest": 15},
                ],
            },
        }
    
    def create_user_profile(self, name: str, age: int, weight: float, 
                           height: float, fitness_level: str, goals: List[str]) -> int:
        """Create a new user profile"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO users (name, age, weight, height, fitness_level, goals)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (name, age, weight, height, fitness_level, json.dumps(goals)))
        
        user_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        print(f"🎉 Welcome to FitBot, {name}! Your profile has been created.")
        return user_id
    
    def generate_workout(self, user_id: int, workout_type: WorkoutType, 
                        duration_minutes: int = 30) -> Dict:
        """Generate a personalized workout plan"""
        # Get user profile
        user = self.get_user_profile(user_id)
        if not user:
            return {"error": "User not found"}
        
        fitness_level = FitnessLevel(user['fitness_level'])
        
        # Get appropriate exercises
        available_exercises = self.exercises.get(workout_type, {}).get(fitness_level, [])
        
        if not available_exercises:
            # Fallback to beginner level if not available
            available_exercises = self.exercises.get(workout_type, {}).get(FitnessLevel.BEGINNER, [])
        
        # Create workout plan
        workout = {
            "workout_type": workout_type.value,
            "duration": duration_minutes,
            "fitness_level": fitness_level.value,
            "warmup": self._get_warmup(),
            "main_exercises": random.sample(available_exercises, 
                                          min(5, len(available_exercises))),
            "cooldown": self._get_cooldown(),
            "tips": self._get_workout_tips(workout_type),
            "motivation": self._get_motivational_message()
        }
        
        return workout
    
    def _get_warmup(self) -> List[Dict]:
        """Get warmup exercises"""
        return [
            {"name": "Arm Circles", "duration": "30s each direction"},
            {"name": "Leg Swings", "duration": "30s each leg"},
            {"name": "Torso Twists", "duration": "30s"},
            {"name": "Light Jogging in Place", "duration": "60s"},
            {"name": "Dynamic Stretching", "duration": "2-3 minutes"},
        ]
    
    def _get_cooldown(self) -> List[Dict]:
        """Get cooldown exercises"""
        return [
            {"name": "Walking in Place", "duration": "60s"},
            {"name": "Quad Stretch", "duration": "30s each leg"},
            {"name": "Hamstring Stretch", "duration": "30s each leg"},
            {"name": "Shoulder Stretch", "duration": "30s each arm"},
            {"name": "Deep Breathing", "duration": "60s"},
        ]
    
    def _get_workout_tips(self, workout_type: WorkoutType) -> List[str]:
        """Get workout-specific tips"""
        tips = {
            WorkoutType.STRENGTH: [
                "Focus on proper form over speed",
                "Control the movement in both directions",
                "Breathe out during exertion, in during release",
                "Stay hydrated between sets",
                "Progressive overload is key to strength gains"
            ],
            WorkoutType.CARDIO: [
                "Maintain a steady pace you can sustain",
                "Keep your core engaged",
                "Land softly to protect your joints",
                "Monitor your heart rate",
                "Gradually increase intensity over time"
            ],
            WorkoutType.HIIT: [
                "Give maximum effort during work periods",
                "Use rest periods to recover fully",
                "Maintain proper form even when tired",
                "Listen to your body",
                "HIIT should be done 2-3 times per week maximum"
            ],
        }
        return tips.get(workout_type, ["Stay focused", "Maintain good form", "Listen to your body"])
    
    def _get_motivational_message(self) -> str:
        """Get a random motivational message"""
        messages = [
            "💪 You've got this! Every rep counts!",
            "🔥 Push yourself, because no one else is going to do it for you!",
            "⭐ Champions are made when no one is watching!",
            "🎯 Focus on progress, not perfection!",
            "🚀 Your only limit is you!",
            "💯 Success starts with self-discipline!",
            "🏆 Train like a champion today!",
            "⚡ Energy and persistence conquer all things!",
            "🌟 Believe in yourself and all that you are!",
            "💥 Make your body the machine you want it to be!"
        ]
        return random.choice(messages)
    
    def log_workout(self, user_id: int, workout_type: str, duration: int, 
                   calories_burned: int, exercises: List[str]) -> None:
        """Log a completed workout"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO workout_history (user_id, workout_type, duration, calories_burned, exercises)
            VALUES (?, ?, ?, ?, ?)
        ''', (user_id, workout_type, duration, calories_burned, json.dumps(exercises)))
        
        conn.commit()
        conn.close()
        
        print(f"✅ Workout logged successfully! Great job! {self._get_motivational_message()}")
    
    def get_user_stats(self, user_id: int) -> Dict:
        """Get user statistics and progress"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get workout statistics
        cursor.execute('''
            SELECT COUNT(*) as total_workouts,
                   SUM(duration) as total_minutes,
                   SUM(calories_burned) as total_calories,
                   MAX(completed_at) as last_workout
            FROM workout_history
            WHERE user_id = ?
        ''', (user_id,))
        
        stats = cursor.fetchone()
        
        # Get workout frequency
        cursor.execute('''
            SELECT workout_type, COUNT(*) as count
            FROM workout_history
            WHERE user_id = ?
            GROUP BY workout_type
        ''', (user_id,))
        
        workout_distribution = cursor.fetchall()
        
        conn.close()
        
        return {
            "total_workouts": stats[0] or 0,
            "total_minutes": stats[1] or 0,
            "total_calories": stats[2] or 0,
            "last_workout": stats[3],
            "workout_distribution": workout_distribution
        }
    
    def get_user_profile(self, user_id: int) -> Dict:
        """Get user profile information"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT name, age, weight, height, fitness_level, goals
            FROM users
            WHERE user_id = ?
        ''', (user_id,))
        
        user = cursor.fetchone()
        conn.close()
        
        if user:
            return {
                "name": user[0],
                "age": user[1],
                "weight": user[2],
                "height": user[3],
                "fitness_level": user[4],
                "goals": json.loads(user[5])
            }
        return None
    
    def recommend_next_workout(self, user_id: int) -> Dict:
        """Recommend the next workout based on history"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get last 5 workouts
        cursor.execute('''
            SELECT workout_type, completed_at
            FROM workout_history
            WHERE user_id = ?
            ORDER BY completed_at DESC
            LIMIT 5
        ''', (user_id,))
        
        recent_workouts = cursor.fetchall()
        conn.close()
        
        if not recent_workouts:
            # First workout - start with full body
            return self.generate_workout(user_id, WorkoutType.FULL_BODY)
        
        # Analyze recent patterns and suggest variety
        recent_types = [w[0] for w in recent_workouts]
        
        # Suggest a different workout type
        all_types = [WorkoutType.STRENGTH, WorkoutType.CARDIO, WorkoutType.FLEXIBILITY]
        for workout_type in all_types:
            if workout_type.value not in recent_types[:2]:
                return self.generate_workout(user_id, workout_type)
        
        # Default to cardio if all recent
        return self.generate_workout(user_id, WorkoutType.CARDIO)


# Example usage
if __name__ == "__main__":
    # Initialize FitBot
    fitbot = FitBot()
    
    # Create a user profile
    user_id = fitbot.create_user_profile(
        name="Alex",
        age=28,
        weight=75.0,
        height=175.0,
        fitness_level=FitnessLevel.INTERMEDIATE.value,
        goals=["Build muscle", "Improve endurance", "Lose 5kg"]
    )
    
    # Generate a strength workout
    workout = fitbot.generate_workout(user_id, WorkoutType.STRENGTH, duration_minutes=45)
    
    print("\n📋 Today's Workout Plan")
    print("=" * 50)
    print(f"Type: {workout['workout_type'].upper()}")
    print(f"Duration: {workout['duration']} minutes")
    print(f"Level: {workout['fitness_level']}")
    print(f"\n{workout['motivation']}")
    
    print("\n🔥 Warm-up (5 minutes):")
    for exercise in workout['warmup']:
        print(f"  • {exercise['name']}: {exercise['duration']}")
    
    print("\n💪 Main Workout:")
    for i, exercise in enumerate(workout['main_exercises'], 1):
        print(f"  {i}. {exercise['name']}")
        if 'sets' in exercise:
            print(f"     Sets: {exercise['sets']}")
        if 'reps' in exercise:
            print(f"     Reps: {exercise['reps']}")
        if 'duration' in exercise:
            print(f"     Duration: {exercise['duration']}")
        if 'rest' in exercise:
            print(f"     Rest: {exercise['rest']}s")
        print()
    
    print("❄️ Cool-down (5 minutes):")
    for exercise in workout['cooldown']:
        print(f"  • {exercise['name']}: {exercise['duration']}")
    
    print("\n💡 Tips:")
    for tip in workout['tips']:
        print(f"  • {tip}")
    
    # Log the workout
    fitbot.log_workout(
        user_id=user_id,
        workout_type=WorkoutType.STRENGTH.value,
        duration=45,
        calories_burned=350,
        exercises=[ex['name'] for ex in workout['main_exercises']]
    )
    
    # Get user statistics
    stats = fitbot.get_user_stats(user_id)
    print(f"\n📊 Your Stats:")
    print(f"  Total Workouts: {stats['total_workouts']}")
    print(f"  Total Minutes: {stats['total_minutes']}")
    print(f"  Total Calories: {stats['total_calories']}")
