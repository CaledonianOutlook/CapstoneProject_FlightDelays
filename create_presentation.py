from pptx import Presentation
from pptx.util import Inches
import os

# Paths
PLOTS_DIR = r"C:\Users\caled\repos\DataScience\CapstoneProject2_FlightDelays\plots"
OUTPUT_PATH = r"C:\Users\caled\repos\DataScience\CapstoneProject2_FlightDelays\Capstone_Presentation_Auto.pptx"

# Slide outline: (Title, Content, Plot filename or None, Speaker notes)
slides = [
    ("Flight Delay Prediction", "Capstone Project\nMachine Learning Classification\nApril 2026", None,
     "Introduce the project goal: predicting flight delays (15+ minutes) using machine learning to help airlines optimize operations and improve customer satisfaction."),
    
    ("Business Problem", "• Flight delays cost airlines $33B annually\n• Passenger dissatisfaction & missed connections\n• Operational inefficiencies & resource allocation\n• Need for proactive delay prediction", None,
     "Emphasize the massive business impact: billions in costs, customer churn, operational chaos. Position ML as a solution for proactive management."),
    
    ("Data Science Problem", "Classification Task:\n• Target: Delay 15+ minutes (binary)\n• ~2.9M flight records (2019-2023)\n• 60/20/20 train/validation/test split\n• Imbalanced classes (77% on-time)", None,
     "Frame as a supervised binary classification problem. Mention class imbalance and the importance of the 3-way split for threshold tuning."),
    
    ("Stakeholders & Value", "Airlines: Crew scheduling, gate management\nPassengers: Proactive notifications, rebooking\nAirports: Resource allocation\nRegulators: Performance monitoring", None,
     "List stakeholders and how each benefits. Emphasize that accurate predictions enable proactive interventions."),
    
    ("Dataset Overview", "Bureau of Transportation Statistics (BTS)\n2019-2023: ~2.9M flights\nFeatures: Airlines, airports, routes, temporal", "01_flights_by_year.png",
     "Describe the data source and why it's authoritative: BTS is the official US government source for aviation statistics, collecting mandatory reports from all major US airlines. This ensures comprehensive, high-quality data. The dataset spans 2019-2023, covering ~2.9 million flights - large enough for robust ML training while recent enough to capture current operational patterns. The year-over-year volume chart shows the data distribution: 2019 had 685k flights, 2020 dropped dramatically to 432k due to COVID-19 (37% decline), then recovered to 581k (2021), 609k (2022), and 616k (2023). This 5-year span captures both normal operations and the pandemic disruption, making our COVID_ERA feature highly predictive. The dataset includes all key features needed for prediction: airline identifiers, origin/destination airports, scheduled vs actual times, delays, and delay attribution. Data quality was high with minimal missing values, allowing us to focus on modeling rather than extensive cleaning."),
    
    ("EDA: COVID-19 Impact", "Flight volume collapsed in 2020\nDelay rates also dropped\nRecovery visible in 2021-2023", "08_covid_impact.png",
     "Highlight the dramatic COVID-19 impact: 2020 saw massive volume drops and altered delay patterns. Recovery began in 2021."),
    
    ("EDA: Temporal Patterns", "Monthly & seasonal trends\nSummer peak travel periods\nHoliday season delays", "02_flights_by_month.png",
     "Point out the clear seasonal pattern: March shows the highest volume (~295k flights, driven by spring break travel), followed by strong summer peaks in July-August (~280k each). September-December drops to ~205-215k flights. These temporal patterns - month, season, departure hour, day of week - will become key predictive features in our model. The pattern suggests that timing matters: certain months and times of day consistently experience higher delay rates. This insight drives our feature engineering approach, where we'll capture both raw temporal features (hour, season) and their interactions to predict delays."),
    
    ("EDA: Airlines & Airports", "Delay rates vary by carrier & airport\nTop origins: ORD, ATL, DFW\nAirline-specific patterns identified", "05_airline_delay_rates.png",
     "Highlight the substantial variation in airline operational performance: JetBlue leads with 26.9% delay rate, followed by Frontier (26.6%) and Allegiant (26.0%), while Alaska Airlines performs best at 18.1% - a 48% difference between highest and lowest. Budget carriers (Spirit, Frontier, Allegiant) consistently show higher delay rates than legacy carriers. Top origin cities by volume are Chicago (152k flights), Atlanta (151k), and Dallas/Fort Worth (126k) - these major hubs handle massive connection traffic. This variation in performance by carrier and route is substantial and will become a key predictor in our model. Airline codes and origin-destination pairs capture operational practices, hub congestion, and route-specific challenges that drive delays. Airlines can use these insights to benchmark against competitors and identify specific routes needing operational improvements."),
    
    ("EDA: Delay Type Analysis", "Carrier delays most common\nWeather delays significant\nLate aircraft propagation", "07_delay_types.png",
     "Delay attribution shows Late Aircraft (37.7%) and Carrier operations (36.7%) dominate, followed by NAS (19.5%), Weather (5.9%), and Security (0.2%). The late aircraft dominance reveals cascading delay propagation - when one flight is delayed, subsequent flights using that aircraft are affected throughout the day. This cascading effect is why historical patterns matter: certain times of day and certain routes will consistently show delays as problems propagate. Carrier delays reflect controllable operational issues - maintenance, crew scheduling, aircraft prep. Together, controllable factors (Late Aircraft + Carrier = 74%) mean airlines can reduce delays through better operational planning, which our predictions will enable."),
    
    ("Feature Engineering", "Baseline Features (13 total):\n• Temporal: YEAR, MONTH, DAY_OF_WEEK, DEP_HOUR\n• Derived: SEASON, TIME_OF_DAY, COVID_ERA, IS_WEEKEND\n• Operational: AIRLINE_CODE, ORIGIN, DEST\n• Route: DISTANCE, CRS_ELAPSED_TIME", "09_correlation_matrix.png",
     "We engineered 13 features for the baseline model. Temporal features capture when the flight occurs: year, month, day of week, and departure hour, plus derived features like season (Spring/Summer/Fall/Winter), time of day (Morning/Afternoon/Evening/Night), COVID era, and weekend indicator. Operational features capture who and where: airline code, origin airport, destination airport. Route features include distance and scheduled flight time. The correlation matrix shows some expected patterns: distance correlates with flight time, and temporal features show relationships with each other. This baseline feature set balances simplicity with predictive power, using only information known at booking time - no historical aggregates or complex interactions yet."),
    
    ("Model Comparison", "4 Algorithms Tested:\n• Logistic Regression (baseline)\n• Random Forest\n• XGBoost ⭐ (Champion: F1=0.388, ROC-AUC=0.687)\n• LightGBM", "10_model_comparison.png",
     "Four algorithms were evaluated on validation data. XGBoost won with F1=0.388 and ROC-AUC=0.687, edging out LightGBM (F1=0.386, ROC-AUC=0.684) by just 0.002 F1 points. Critically, XGBoost achieved the highest recall at 63.6% - essential for this use case where missing a delay (false negative) costs more than a false alarm. Random Forest had highest accuracy (65.3%) but lowest recall (59.6%), making it unsuitable despite strong overall performance. Logistic Regression served as baseline (F1=0.347). XGBoost also trained efficiently in just 11 seconds versus 93 seconds for Logistic Regression, making it ideal for production retraining. The close competition between XGBoost and LightGBM validates our gradient boosting approach, but XGBoost's superior recall sealed its selection as champion."),
    
    ("Feature Importance", "Top Predictors (Baseline Model):\n• TIME_OF_DAY: 24.1%\n• COVID_ERA: 21.2%\n• DEP_HOUR: 17.5%\n• SEASON: 8.0%\n• YEAR: 7.4%", "11_feature_importance.png",
     "The chart shows feature importance from the baseline XGBoost model (left) and averaged across all algorithms (right). In the baseline XGBoost model, TIME_OF_DAY dominates at 24.1%, followed by COVID_ERA (21.2%) and DEP_HOUR (17.5%) - temporal features clearly drive predictions. SEASON (8.0%), YEAR (7.4%), and AIRLINE_CODE (5.3%) round out the top 6. Notably, DISTANCE ranks #9 at only 2.6%, suggesting delay patterns depend more on when and who than how far. The right panel shows that when averaged across all models (including tree-based and linear), AIRLINE_CODE becomes most important, highlighting how different algorithm families value features differently. The key insight: temporal patterns (when the flight occurs) are more predictive than route characteristics (how far it travels), validating our hypothesis that delays follow time-based patterns."),
    
    ("Threshold Optimization", "Default (0.50): Recall=63.6%, F1=0.388\nOptimized (0.45): Recall=74.5%, F1=0.379\n\n+10.9% recall improvement\nRecall target 70%+ achieved!", "12_threshold_tuning.png",
     "After selecting XGBoost as champion, we optimized the classification threshold to maximize recall while monitoring tradeoffs. The default threshold of 0.50 treats false negatives (missed delays) and false positives (false alarms) as equally costly - an inappropriate assumption for delay prediction where missing a true delay costs far more than a false alarm. We tested thresholds from 0.10 to 0.85 in 0.05 increments. Lowering from 0.50 to 0.45 boosted recall from 63.6% to 74.5% (+10.9%), achieving our 70%+ recall target. The cost: precision dropped from 27.9% to 25.5% (more false alarms), and F1 decreased slightly from 0.388 to 0.379. ROC-AUC remained constant at 0.687 since it's threshold-independent. The left chart shows the precision-recall curve with our optimal point marked where we cross the 70% recall target. The right chart visualizes how metrics shift across thresholds - recall rises steadily as threshold decreases while precision falls, with F1 peaking around 0.45-0.50. This 0.45 threshold means we flag a flight as delayed if the model predicts 45%+ probability, casting a wider net to catch more delays at the expense of more false alarms - the right tradeoff for operational planning where advance warning enables proactive interventions."),
    
    ("Test Set Results", "Final Performance (Threshold=0.45):\n• Recall: 73.0%\n• Precision: 25.8%\n• F1: 0.382\n• ROC-AUC: 0.688\n\nValidation matches Test - No overfitting", "13_confusion_matrix_comparison.png",
     "This slide presents the final unbiased evaluation on the held-out test set (584k flights, 20% of data, never seen during training or tuning). The confusion matrices compare default threshold (left) vs optimized threshold (right) performance. With the default 0.50 threshold, the model missed 38,908 delays (FN) while correctly identifying 67,864 (TP) - only 63.6% recall. The optimized 0.45 threshold dramatically improved this: false negatives dropped to 27,264 while true positives rose to 79,508, achieving 73.0% recall. The tradeoff: false positives increased from 175,230 to 232,906 (more false alarms), reducing precision from 27.9% to 25.8%. This is the right tradeoff for operational planning. The critical validation: test set recall (73.0%) is nearly identical to validation recall (74.5%), confirming the model generalizes without overfitting. F1 scores also align (test 0.382 vs validation 0.379), and ROC-AUC remains stable at 0.688. This consistency proves our threshold optimization didn't overfit to validation data. The model successfully achieved our 70%+ recall target on unseen data, meaning it catches 73 out of every 100 actual delays - providing airlines actionable advance warning for 3 out of 4 delay events. With 584k test flights, this translates to correctly predicting roughly 98k of 134k actual delays, enabling proactive crew scheduling, gate reassignments, and passenger notifications that minimize cascading operational disruptions."),
    
    ("Model Enhancement: V2 Features", "Advanced Feature Engineering:\n• Added 12 historical aggregate features\n• HOUR_DELAY_RATE: #1 predictor (26.6%)\n• ROUTE_DELAY_RATE: #3 (11.2%)\n• AIRLINE_DELAY_RATE: #7 (3.9%)\n\n25 total features vs 13 baseline", "15_feature_importance_v2.png",
     "After validating the baseline model, we explored advanced feature engineering to push performance further. V2 added 12 engineered features: historical aggregates capturing learned delay rates by hour, route, and airline; interaction features combining airline with time/season; and advanced temporal features like rush hour indicators. The V2 model revealed that historical patterns are extremely predictive: HOUR_DELAY_RATE (what % of flights at this hour are typically delayed) jumped to #1 importance at 26.6%, ROUTE_DELAY_RATE (historical delay rate for this origin-destination pair) ranked #3 at 11.2%, and AIRLINE_DELAY_RATE ranked #7 at 3.9%. The chart compares baseline (left) vs V2 (right) feature importance, showing how historical aggregates dominate the enhanced model. These features encode real operational dynamics: certain hours see cascading delays, certain routes face chronic congestion, and certain airlines have systemic challenges. However, V2 requires a database to compute these historical rates in production, so the baseline model was deployed first for simplicity."),
    
    ("API Deployment", "FastAPI Web Interface:\n• Real-time predictions\n• User-friendly HTML form\n• Model: XGBoost (threshold=0.45)\n• Preprocessing pipeline included", None,
     "Demonstrate the deployed API running live on Render.com at flight-delay-predictor-6zef.onrender.com. The interface provides a user-friendly HTML form where stakeholders can input flight characteristics: year, airline, route, departure time, season, and flight details. When submitted, the API preprocesses the inputs automatically - encoding categorical variables (airline codes, airports) using the same label encoders from training, and scaling numeric features (departure hour, distance, flight time) using the fitted scaler. The XGBoost model then generates a prediction using the optimized 0.45 threshold. Results display immediately: delay predicted (yes/no), probability percentage, confidence level (low/medium/high based on distance from threshold), and prediction timestamp. The entire preprocessing and inference pipeline is self-contained - no manual feature engineering needed. Note: the free tier auto-sleeps after 15 minutes of inactivity, so the first request after sleep takes 30-60 seconds (cold start), but subsequent requests are instant. This demonstrates production-ready ML: the model we trained in the notebook is now serving real-time predictions via a web interface that non-technical stakeholders can use."),
    
    ("Summary & Next Steps", "Champion: XGBoost (Recall=73%, ROC-AUC=0.688)\n15 plots, 4 trained models, API deployed\nThreshold optimized for recall\n\nNext: Real-time data integration, A/B testing", None,
     "Summarize the project achievements and business value delivered. We successfully built and deployed a flight delay prediction system that achieves 73% recall - meaning it catches 3 out of 4 actual delays, providing airlines actionable advance warning for proactive interventions. This enables crew scheduling adjustments, gate reassignments, and passenger notifications that minimize cascading operational disruptions and the $33 billion annual cost of delays. The XGBoost champion model (F1=0.388, ROC-AUC=0.688) was selected from 4 algorithms after rigorous evaluation, with threshold optimization pushing recall from 63.6% to 74.5% while maintaining generalization (validation and test metrics align closely, proving no overfitting). We created 15 visualizations for EDA insights, engineered 13 baseline features plus 12 advanced V2 features, and deployed a production-ready FastAPI interface on Render.com that stakeholders can use immediately. Next steps for production enhancement: (1) Deploy V2 model with historical aggregates for improved accuracy - requires adding a database to compute real-time delay rates by hour/route/airline; (2) Integrate real-time weather API for dynamic weather features; (3) A/B test in production comparing baseline vs V2 model performance on live traffic; (4) Implement model monitoring to detect data drift and trigger retraining; (5) Expand to predict delay duration (regression) in addition to binary delay/on-time. Thank you - open for questions."),
]

prs = Presentation()

for title, content, plot_file, notes in slides:
    slide_layout = prs.slide_layouts[1]  # Title & Content
    slide = prs.slides.add_slide(slide_layout)
    slide.shapes.title.text = title
    slide.placeholders[1].text = content

    # Insert plot if specified
    if plot_file:
        plot_path = os.path.join(PLOTS_DIR, plot_file)
        if os.path.exists(plot_path):
            left = Inches(4.5)
            top = Inches(2)
            width = Inches(5)
            slide.shapes.add_picture(plot_path, left, top, width=width)
        else:
            print(f"Plot not found: {plot_path}")

    # Add speaker notes
    notes_slide = slide.notes_slide
    text_frame = notes_slide.notes_text_frame
    text_frame.text = notes

prs.save(OUTPUT_PATH)
print(f"Presentation saved to {OUTPUT_PATH}")
