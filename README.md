🧠 MindSense – Your Personal Wellness Companion

An EDA-Based Wellness Support Application Using Hidden Markov Models (HMM)

#🌿 About the Project

MindSense is a wellness-support web application designed to help users explore physiological patterns, reflect on their feelings, and access simple relaxation activities.

The project uses Electrodermal Activity (EDA) data and a Hidden Markov Model (HMM) to explore patterns associated with historical relaxation and stress-induction recording conditions.

MindSense combines machine learning concepts with a psychology-inspired user experience to encourage self-awareness and mindful reflection.

> Important:MindSense is an educational wellness-support prototype. Its model estimates patterns in experimental recordings; it does not diagnose stress, detect a person's actual emotional state, or replace professional mental-health care.

🎯 Project Objectives

- Explore physiological patterns using EDA recordings.
- Apply Hidden Markov Models to sequential physiological data.
- Study patterns associated with relaxation and stress-induction conditions.
- Develop an interactive wellness-support website.
- Provide guided relaxation and personal reflection features.

✨ Key Features

1. Home
An introduction to MindSense and its wellness-support purpose.

2. Physiological Wellness Check
An interactive space for users to reflect on their feelings and record wellness check-ins.

3. Relaxation Centre
Includes guided breathing exercises, grounding activities, and supportive reminders.

4. Personal Journal
Allows users to record and review their wellness check-ins.

5. HMM Demonstration
Allows users to explore historical EDA recordings and view the model's estimated recording-condition category.

6. Live Simulation
Replays historical EDA recordings to demonstrate how physiological data can be explored over time. This is a simulation, not a real-time wearable connection.

7. Support Centre
Provides general wellness guidance and information about accessing professional support.

🤖 Machine Learning Methodology

MindSense uses a Hidden Markov Model (HMM) to explore sequential EDA observations.

An HMM is a probabilistic model that represents sequences using hidden states and observable data.

The project workflow includes:

1. EDA dataset preparation.
2. Data exploration and preprocessing.
3. Feature preparation for sequential modelling.
4. HMM training.
5. Model evaluation.
6. Saving the trained model.
7. Integrating the model into the Streamlit application.

The trained model is stored in:

`models/mindsense_hmm_bundle.pkl`

The model explores patterns associated with the experimental recording conditions labelled relaxation and stress-induction.

📊 Model Evaluation

The current model achieved approximately 53.85% accuracy on a held-out test set of 26 recordings from 13 participants.

This result indicates limited predictive performance. Model outputs should be interpreted as experimental estimates, not reliable psychological assessments or clinical stress measurements.

🛠️ Technologies Used

| Technology | Purpose |

| Python | Core programming language |
| Streamlit | Interactive web application |
| Pandas | Data handling |
| NumPy | Numerical operations |
| Scikit-learn | Machine learning utilities |
| hmmlearn | Hidden Markov Model implementation |
| Plotly | Interactive visualizations |
| SQLite | Local journal storage |

📁 Project Structure

```text
MindSense/
│
├── app.py
├── mindsense_engine.py
├── journal_storage.py
├── requirements.txt
│
├── data/
│   └── eda.csv
│
└── models/
    └── mindsense_hmm_bundle.pkl
```

⚙️ Installation and Setup

Prerequisites

- Python 3.10 or a compatible version
- pip
- Git (optional)

Step 1: Clone the repository

```bash
git clone https://github.com/128177011-glitch/MindSense-Wellness-Companion.git
```

Step 2: Open the project directory

```bash
cd MindSense-Wellness-Companion
```

Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

Step 4: Run the application

```bash
streamlit run app.py
```

The application will open in your browser.

📂 Important Project Files

- `app.py` – Main Streamlit web application.
- `mindsense_engine.py` – HMM model integration and prediction logic.
- `journal_storage.py` – Local journal storage functionality.
- `requirements.txt` – Required Python packages.
- `data/eda.csv` – EDA dataset used by the project.
- `models/mindsense_hmm_bundle.pkl` – Saved trained HMM model bundle.

🔒 Privacy and Limitations

- MindSense is an academic prototype and not a medical device.
- Model estimates are not diagnoses or clinical assessments.
- The Live section uses historical data replay rather than a connected wearable.
- Journal entries are stored locally using SQLite.
- Model performance is limited and requires further research and validation.
- Users experiencing mental-health concerns should seek qualified professional support.

🚀 Future Enhancements

- Integration with actual wearable sensors.
- Larger and more diverse physiological datasets.
- Improved model validation and predictive performance.
- Enhanced personalized wellness recommendations.
- Secure cloud-based journal storage.
- Further usability and accessibility improvements.

👩‍💻 Project

Project Name:MindSense – Your Personal Wellness Companion

Domain:Machine Learning | Physiological Data Analysis | Digital Wellness

Primary Model:Hidden Markov Model (HMM)

**Application Framework:** Streamlit

---

*MindSense aims to bring machine learning and mindful self-reflection together through an accessible wellness-support experience.* 🌿
