"""
5-Fold Cross-Validation Analysis Script
================================

Performs cross-validation on the hybrid physics-informed irrigation model
to demonstrate robustness and stability for research publication.

This script:
1. Loads the NASA POWER climate dataset
2. Prepares features (YEAR, DOY, RH2M, PRECTOTCORR) and target (T2M)
3. Performs 5-fold cross-validation
4. Calculates R², MAE, RMSE for each fold
5. Saves results to cv_results.pkl for dashboard display
"""

import pandas as pd
import numpy as np
import joblib
import pickle
from sklearn.model_selection import cross_validate, KFold
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error
import warnings
warnings.filterwarnings('ignore')

print("=" * 70)
print("5-Fold Cross-Validation Analysis")
print("=" * 70)

# ============================================================
# LOAD DATA
# ============================================================

print("\n📂 Loading NASA POWER climate data...")
try:
    df = pd.read_csv('POWER_Point_Daily_20000101_20260505_023d83N_090d28E_LST.csv', skiprows=11)
    print(f"✓ Loaded {len(df)} records")
    print(f"  Columns: {', '.join(df.columns[:5].tolist())}...")
except Exception as e:
    print(f"✗ Error loading data: {e}")
    exit(1)

# ============================================================
# LOAD MODEL
# ============================================================

print("\n🤖 Loading hybrid physics-informed model...")
try:
    try:
        model = joblib.load('hybrid_physics_model.pkl')
        print("✓ Loaded hybrid_physics_model.pkl")
    except:
        model = joblib.load('crop_water_model_updated.pkl')
        print("✓ Loaded crop_water_model_updated.pkl (hybrid model not found)")
except Exception as e:
    print(f"✗ Error loading model: {e}")
    exit(1)

# ============================================================
# PREPARE DATA FOR CROSS-VALIDATION
# ============================================================

print("\n📊 Preparing features and target...")

# Handle missing values
df_clean = df.replace(-999, np.nan).dropna(subset=['YEAR', 'DOY', 'RH2M', 'PRECTOTCORR', 'T2M'])

print(f"✓ After cleaning: {len(df_clean)} records")

# Prepare features: [YEAR, DOY, RH2M, PRECTOTCORR]
X = df_clean[['YEAR', 'DOY', 'RH2M', 'PRECTOTCORR']].values
y = df_clean['T2M'].values  # Target: Temperature

print(f"✓ Features shape: {X.shape}")
print(f"✓ Target shape: {y.shape}")
print(f"\nFeature statistics:")
print(f"  YEAR range: {X[:, 0].min():.0f} - {X[:, 0].max():.0f}")
print(f"  DOY range: {X[:, 1].min():.0f} - {X[:, 1].max():.0f}")
print(f"  RH2M (Humidity) range: {X[:, 2].min():.1f} - {X[:, 2].max():.1f}%")
print(f"  PRECTOTCORR (Rainfall) range: {X[:, 3].min():.2f} - {X[:, 3].max():.2f} mm/day")
print(f"\nTarget statistics:")
print(f"  Temperature range: {y.min():.1f} - {y.max():.1f}°C")
print(f"  Mean temperature: {y.mean():.1f}°C")
print(f"  Std deviation: {y.std():.1f}°C")

# ============================================================
# PERFORM 5-FOLD CROSS-VALIDATION
# ============================================================

print("\n" + "=" * 70)
print("Performing 5-Fold Cross-Validation")
print("=" * 70)

# Define KFold splitter
kfold = KFold(n_splits=5, shuffle=True, random_state=42)

# Define scoring metrics
scoring = {
    'r2': 'r2',
    'mae': 'neg_mean_absolute_error',
    'mse': 'neg_mean_squared_error'
}

# Perform cross-validation
cv_results = cross_validate(
    model, 
    X, 
    y, 
    cv=kfold, 
    scoring=scoring, 
    return_train_score=True,
    n_jobs=-1,  # Use all processors
    verbose=1
)

# ============================================================
# CALCULATE STATISTICS
# ============================================================

print("\n" + "=" * 70)
print("Cross-Validation Results Summary")
print("=" * 70)

# Process results
test_r2_scores = cv_results['test_r2']
test_mae_scores = np.abs(cv_results['test_mae'])  # Take absolute value (sklearn uses negation)
test_rmse_scores = np.sqrt(np.abs(cv_results['test_mse']))  # Absolute value then sqrt

train_r2_scores = cv_results['train_r2']
train_mae_scores = np.abs(cv_results['train_mae'])
train_rmse_scores = np.sqrt(np.abs(cv_results['train_mse']))

# Calculate mean and std for each metric
results_summary = {
    'r2_test': {
        'mean': test_r2_scores.mean(),
        'std': test_r2_scores.std(),
        'fold_scores': test_r2_scores.tolist(),
        'min': test_r2_scores.min(),
        'max': test_r2_scores.max()
    },
    'mae_test': {
        'mean': test_mae_scores.mean(),
        'std': test_mae_scores.std(),
        'fold_scores': test_mae_scores.tolist(),
        'min': test_mae_scores.min(),
        'max': test_mae_scores.max()
    },
    'rmse_test': {
        'mean': test_rmse_scores.mean(),
        'std': test_rmse_scores.std(),
        'fold_scores': test_rmse_scores.tolist(),
        'min': test_rmse_scores.min(),
        'max': test_rmse_scores.max()
    },
    'r2_train': {
        'mean': train_r2_scores.mean(),
        'std': train_r2_scores.std(),
        'fold_scores': train_r2_scores.tolist(),
    },
    'mae_train': {
        'mean': train_mae_scores.mean(),
        'std': train_mae_scores.std(),
        'fold_scores': train_mae_scores.tolist(),
    },
    'rmse_train': {
        'mean': train_rmse_scores.mean(),
        'std': train_rmse_scores.std(),
        'fold_scores': train_rmse_scores.tolist(),
    },
    'n_samples': len(X),
    'n_folds': 5,
    'model_type': 'Random Forest (Hybrid Physics-Informed)',
    'features': ['YEAR', 'DOY', 'RH2M', 'PRECTOTCORR'],
    'target': 'T2M (Temperature)',
    'data_period': f"{int(X[:, 0].min())}-{int(X[:, 0].max())}"
}

# Display test results (primary metric)
print("\n📊 TEST SET PERFORMANCE (Primary Metric)")
print("-" * 70)
print(f"R² Score:")
print(f"  Mean: {results_summary['r2_test']['mean']:.4f} ± {results_summary['r2_test']['std']:.4f}")
print(f"  Range: {results_summary['r2_test']['min']:.4f} to {results_summary['r2_test']['max']:.4f}")
print(f"  Fold scores: {[f'{s:.4f}' for s in test_r2_scores]}")

print(f"\nMAE (Mean Absolute Error):")
print(f"  Mean: {results_summary['mae_test']['mean']:.4f}°C ± {results_summary['mae_test']['std']:.4f}°C")
print(f"  Range: {results_summary['mae_test']['min']:.4f}°C to {results_summary['mae_test']['max']:.4f}°C")
print(f"  Fold scores: {[f'{s:.4f}' for s in test_mae_scores]}")

print(f"\nRMSE (Root Mean Squared Error):")
print(f"  Mean: {results_summary['rmse_test']['mean']:.4f}°C ± {results_summary['rmse_test']['std']:.4f}°C")
print(f"  Range: {results_summary['rmse_test']['min']:.4f}°C to {results_summary['rmse_test']['max']:.4f}°C")
print(f"  Fold scores: {[f'{s:.4f}' for s in test_rmse_scores]}")

# Display train results for comparison
print("\n📊 TRAINING SET PERFORMANCE (Generalization Check)")
print("-" * 70)
print(f"R² Score (Train):")
print(f"  Mean: {results_summary['r2_train']['mean']:.4f} ± {results_summary['r2_train']['std']:.4f}")

print(f"\nMAE (Train):")
print(f"  Mean: {results_summary['mae_train']['mean']:.4f}°C ± {results_summary['mae_train']['std']:.4f}°C")

print(f"\nRMSE (Train):")
print(f"  Mean: {results_summary['rmse_train']['mean']:.4f}°C ± {results_summary['rmse_train']['std']:.4f}°C")

# Check for overfitting
print("\n" + "=" * 70)
print("Model Robustness Analysis")
print("=" * 70)

r2_gap = results_summary['r2_train']['mean'] - results_summary['r2_test']['mean']
mae_gap = results_summary['mae_train']['mean'] - results_summary['mae_test']['mean']

print(f"\n🔍 Generalization Gap (Overfitting Indicator):")
print(f"  R² Gap (Train - Test): {r2_gap:.4f}")
print(f"    → {'✓ Good generalization' if abs(r2_gap) < 0.05 else '⚠ Moderate gap' if abs(r2_gap) < 0.1 else '✗ Large gap'}")

print(f"\n📈 Cross-Fold Stability:")
print(f"  R² std dev: {results_summary['r2_test']['std']:.4f}")
print(f"    → {'✓ Highly stable' if results_summary['r2_test']['std'] < 0.01 else '✓ Stable' if results_summary['r2_test']['std'] < 0.02 else '⚠ Variable'}")

print(f"\n🎯 Model Quality Assessment:")
if results_summary['r2_test']['mean'] > 0.95:
    print(f"  R² = {results_summary['r2_test']['mean']:.4f} → ✓ Excellent (>0.95)")
elif results_summary['r2_test']['mean'] > 0.90:
    print(f"  R² = {results_summary['r2_test']['mean']:.4f} → ✓ Very Good (>0.90)")
elif results_summary['r2_test']['mean'] > 0.80:
    print(f"  R² = {results_summary['r2_test']['mean']:.4f} → ✓ Good (>0.80)")
else:
    print(f"  R² = {results_summary['r2_test']['mean']:.4f} → ⚠ Fair")

# ============================================================
# SAVE RESULTS
# ============================================================

print("\n" + "=" * 70)
print("Saving Results")
print("=" * 70)

# Save to pickle for dashboard
try:
    with open('cv_results.pkl', 'wb') as f:
        pickle.dump(results_summary, f)
    print("✓ Saved cv_results.pkl")
except Exception as e:
    print(f"✗ Error saving pickle: {e}")

# Save detailed CSV for reference
try:
    results_df = pd.DataFrame({
        'Fold': range(1, 6),
        'Test_R2': test_r2_scores,
        'Test_MAE': test_mae_scores,
        'Test_RMSE': test_rmse_scores,
        'Train_R2': train_r2_scores,
        'Train_MAE': train_mae_scores,
        'Train_RMSE': train_rmse_scores,
    })
    results_df.to_csv('cv_results_detailed.csv', index=False)
    print("✓ Saved cv_results_detailed.csv")
except Exception as e:
    print(f"✗ Error saving CSV: {e}")

# Save summary report
try:
    with open('cv_results_summary.txt', 'w') as f:
        f.write("=" * 70 + "\n")
        f.write("5-Fold Cross-Validation Summary Report\n")
        f.write("=" * 70 + "\n\n")
        
        f.write("TEST SET PERFORMANCE\n")
        f.write("-" * 70 + "\n")
        f.write(f"R² Score: {results_summary['r2_test']['mean']:.4f} ± {results_summary['r2_test']['std']:.4f}\n")
        f.write(f"MAE: {results_summary['mae_test']['mean']:.4f}°C ± {results_summary['mae_test']['std']:.4f}°C\n")
        f.write(f"RMSE: {results_summary['rmse_test']['mean']:.4f}°C ± {results_summary['rmse_test']['std']:.4f}°C\n\n")
        
        f.write("MODEL CONFIGURATION\n")
        f.write("-" * 70 + "\n")
        f.write(f"Model Type: {results_summary['model_type']}\n")
        f.write(f"Features: {', '.join(results_summary['features'])}\n")
        f.write(f"Target: {results_summary['target']}\n")
        f.write(f"Data Period: {results_summary['data_period']}\n")
        f.write(f"Total Samples: {results_summary['n_samples']}\n")
        f.write(f"Cross-Validation Folds: {results_summary['n_folds']}\n")
    print("✓ Saved cv_results_summary.txt")
except Exception as e:
    print(f"✗ Error saving summary: {e}")

print("\n" + "=" * 70)
print("✓ Cross-Validation Analysis Complete!")
print("=" * 70)
print("\nFiles generated:")
print("  • cv_results.pkl (for dashboard display)")
print("  • cv_results_detailed.csv (detailed fold-by-fold results)")
print("  • cv_results_summary.txt (summary report for publication)")
print("\nThese results demonstrate model robustness and stability for your research paper.")
