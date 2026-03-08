# FitBot - AI Personal Workout Coach 🤖

A complete web application for personalized fitness training with AI-powered workout recommendations.

## Features

✅ **User Registration & Login** - Create and manage your fitness profile  
✅ **Personalized Workout Plans** - Weekly plans tailored to your fitness level  
✅ **Workout Tracking** - Log completed workouts with details  
✅ **Progress Reports** - Track your fitness improvements over time  
✅ **Dashboard** - Overview of your stats and recent activity  
✅ **Profile Management** - Update your fitness goals and preferences  
✅ **AI-Powered Recommendations** - Smart intensity adjustments based on performance  

## Installation

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the Application

```bash
python app.py
```

The app will start on `http://localhost:5000`

## Usage

### First Time Users

1. **Register** - Click on Register and fill in your profile:
   - Basic info (name, age, weight, height)
   - Fitness level (Beginner, Intermediate, Advanced, Expert)
   - Fitness goals (Build muscle, Lose weight, etc.)

2. **Generate Workout Plan** - Get a personalized 7-day workout plan

3. **Start Workout** - Follow the exercises for each day

4. **Track Progress** - Monitor your improvements over time

### Returning Users

- Use your **User ID** to login
- Access your dashboard for quick stats
- Generate new or follow existing plans

## Project Structure

```
fitbot/
├── app.py                 # Flask web application
├── fitbot.py             # Core FitBot engine & database
├── ai_features.py        # AI-powered features
├── main.py               # Command-line example
├── requirements.txt      # Python dependencies
├── templates/            # HTML templates
│   ├── base.html        # Base template
│   ├── register.html    # Registration page
│   ├── login.html       # Login page
│   ├── dashboard.html   # Main dashboard
│   ├── workout_plan.html # Weekly plans
│   ├── workout_session.html # Active workout
│   ├── progress.html    # Progress reports
│   └── profile.html     # User profile
└── static/
    └── style.css        # Styling
```

## Database

The app uses SQLite database (`fitbot.db`) with three main tables:

- **users** - User profiles and fitness info
- **workout_history** - Logged workouts
- **progress** - Progress tracking data

## Features in Detail

### 🎯 Personalized Workout Plans
- Based on fitness level and goals
- Mix of strength, cardio, flexibility, HIIT, yoga
- Includes rest days and recovery recommendations

### 📊 Progress Tracking
- Monitor consistency and improvement
- Track calories burned and weight changes
- View endurance improvements

### 💪 Exercise Database
- Exercises for all fitness levels
- Detailed instructions (sets, reps, duration)
- Tailored to your abilities

### 🤖 AI Features
- Automatic intensity adjustment
- Recovery recommendations
- Calorie burn predictions
- Adaptive difficulty scaling

## Example User Journey

1. Register with your fitness details
2. Generate a weekly workout plan
3. Start Day 1 workout and complete exercises
4. Log the workout (automatic calorie calculation)
5. Check dashboard to see stats
6. View progress report after several workouts
7. Update profile to change goals
8. Get adjusted recommendations next week

## Tips

- Start with your actual fitness level for better recommendations
- Log every workout for accurate progress tracking
- Update your profile if your goals change
- Rest days are important for recovery - don't skip them!
- Track your weight regularly for better insights

## Support

For issues or feature requests, check the code or modify the templates/logic as needed.

Happy training! 💪
