# main.py - Example implementation
from fitbot import FitBot, FitnessLevel
from ai_features import FitBotAI, ProgressTracker, create_smart_workout_plan

def main():
    fitbot = FitBot()
    ai = FitBotAI()
    tracker = ProgressTracker()
    
    # Welcome message
    print("🤖 Welcome to FitBot - Your AI Personal Workout Coach!")
    print("=" * 50)
    
    # Create or load user profile
    user_id = fitbot.create_user_profile(
        name="Sarah",
        age=25,
        weight=65.0,
        height=165.0,
        fitness_level=FitnessLevel.INTERMEDIATE.value,
        goals=["Build muscle", "Improve endurance"]
    )
    
    # Generate weekly plan
    print("\n📅 Generating your personalized weekly workout plan...")
    weekly_plan = create_smart_workout_plan(fitbot, ai, user_id, week_number=1)
    
    # Display week overview
    print("\n🗓️ WEEK 1 TRAINING SCHEDULE")
    print("-" * 40)
    
    for day_plan in weekly_plan:
        day = day_plan['day']
        if day_plan.get('type') == 'Rest Day':
            print(f"Day {day}: 😴 REST DAY")
            print(f"  Activities: {', '.join(day_plan['activities'])}")
        else:
            workout = day_plan['workout']
            print(f"Day {day}: {workout['workout_type'].upper()}")
            print(f"  ⚡ Intensity: {day_plan['intensity']}/10")
            print(f"  🔥 Est. Calories: {day_plan['estimated_calories']}")
            print(f"  ⏱️ Duration: {workout['duration']} min")
        print()
    
    # Simulate workout completion and feedback
    print("\n💪 Starting today's workout...")
    today_workout = weekly_plan[0]['workout']
    
    # Display detailed workout
    print(f"\n{today_workout['motivation']}")
    print("\nReady? Let's begin! 🚀")
    
    # After workout - log it
    fitbot.log_workout(
        user_id=user_id,
        workout_type=today_workout['workout_type'],
        duration=today_workout['duration'],
        calories_burned=280,
        exercises=[ex['name'] for ex in today_workout['main_exercises']]
    )
    
    # Get progress report
    print("\n" + tracker.generate_progress_report({
        'weight_change': -2.5,
        'weight_change_percent': -3.8,
        'consistency_score': 85,
        'endurance_improvement': 10
    }))

if __name__ == "__main__":
    main()
