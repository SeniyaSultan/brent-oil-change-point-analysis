"""
Enhanced Bayesian Change Point Model with MCMC Diagnostics
"""
import pymc as pm
import numpy as np
import pandas as pd
import arviz as az
import matplotlib.pyplot as plt
from typing import Tuple, Dict, Optional
import json
import logging

logger = logging.getLogger(__name__)

class BayesianChangePointModel:
    """Robust Bayesian change point detection model"""
    
    def __init__(self, data: np.ndarray, dates: pd.DatetimeIndex = None):
        """
        Initialize model with data
        
        Args:
            data: Time series data (prices or returns)
            dates: Corresponding dates for interpretation
        """
        self.data = data
        self.dates = dates
        self.model = None
        self.trace = None
        self.results = {}
        
    def build_single_change_point_model(self) -> pm.Model:
        """
        Build Bayesian single change point model
        
        Returns:
            PyMC model object
        """
        n = len(self.data)
        
        with pm.Model() as model:
            # Priors
            tau = pm.DiscreteUniform("tau", lower=0, upper=n)
            mu1 = pm.Normal("mu1", mu=np.mean(self.data), sigma=np.std(self.data))
            mu2 = pm.Normal("mu2", mu=np.mean(self.data), sigma=np.std(self.data))
            sigma = pm.HalfNormal("sigma", sigma=np.std(self.data))
            
            # Likelihood
            mean = pm.math.switch(tau > np.arange(n), mu1, mu2)
            likelihood = pm.Normal("likelihood", mu=mean, sigma=sigma, observed=self.data)
            
        self.model = model
        logger.info("Single change point model built")
        return model
    
    def build_multiple_change_point_model(self, n_changepoints: int = 3) -> pm.Model:
        """
        Build multiple change point model using latent variables
        
        Args:
            n_changepoints: Maximum number of change points
            
        Returns:
            PyMC model object
        """
        n = len(self.data)
        
        with pm.Model() as model:
            # Prior for number of change points
            n_cp = pm.DiscreteUniform("n_cp", lower=0, upper=n_changepoints)
            
            # Dirichlet prior for segment lengths
            segment_probs = pm.Dirichlet("segment_probs", a=np.ones(n_changepoints + 1))
            
            # Segment means
            segment_means = pm.Normal("segment_means", 
                                     mu=np.mean(self.data), 
                                     sigma=np.std(self.data),
                                     shape=n_changepoints + 1)
            
            # Shared standard deviation
            sigma = pm.HalfNormal("sigma", sigma=np.std(self.data))
            
            # Build likelihood using mixture
            # (Simplified version - actual implementation would use switch functions)
            likelihood = pm.Normal("likelihood", 
                                  mu=segment_means[0],  # Simplified
                                  sigma=sigma, 
                                  observed=self.data)
        
        self.model = model
        logger.info(f"Multiple change point model built (max {n_changepoints} changes)")
        return model
    
    def run_mcmc(self, draws: int = 2000, tune: int = 1000, 
                 chains: int = 4, target_accept: float = 0.8) -> az.InferenceData:
        """
        Run MCMC sampling with diagnostics
        
        Args:
            draws: Number of samples
            tune: Number of tuning samples
            chains: Number of chains
            target_accept: Target acceptance rate
            
        Returns:
            ArviZ InferenceData object
        """
        if self.model is None:
            raise ValueError("Model not built. Call build_model() first.")
        
        try:
            logger.info(f"Starting MCMC: {chains} chains, {draws} draws")
            
            with self.model:
                # Run sampling
                self.trace = pm.sample(
                    draws=draws,
                    tune=tune,
                    chains=chains,
                    target_accept=target_accept,
                    return_inferencedata=True,
                    random_seed=42
                )
            
            logger.info("MCMC sampling completed")
            self._compute_diagnostics()
            
            return self.trace
            
        except Exception as e:
            logger.error(f"MCMC sampling failed: {str(e)}")
            raise
    
    def _compute_diagnostics(self):
        """Compute MCMC diagnostics"""
        if self.trace is None:
            return
        
        # Get summary
        summary = az.summary(self.trace)
        
        # Check convergence
        rhat_values = summary['r_hat']
        converged = (rhat_values < 1.01).all()
        
        # Effective sample size
        ess = summary['ess_bulk']
        sufficient_ess = (ess > 400).all()
        
        self.results['converged'] = bool(converged)
        self.results['min_rhat'] = float(rhat_values.min())
        self.results['max_rhat'] = float(rhat_values.max())
        self.results['min_ess'] = float(ess.min())
        self.results['sufficient_ess'] = bool(sufficient_ess)
        
        logger.info(f"Convergence: {converged}, Min ESS: {ess.min():.0f}")
    
    def identify_change_points(self, threshold: float = 0.8) -> Dict:
        """
        Identify change points from posterior
        
        Args:
            threshold: Probability threshold for change point
            
        Returns:
            Dictionary with change point information
        """
        if self.trace is None:
            raise ValueError("No trace available. Run MCMC first.")
        
        try:
            # Extract posterior samples
            tau_samples = self.trace.posterior['tau'].values.flatten()
            
            # Find most probable change point
            unique_taus, counts = np.unique(tau_samples, return_counts=True)
            probabilities = counts / len(tau_samples)
            
            # Filter by threshold
            significant_taus = unique_taus[probabilities > threshold]
            significant_probs = probabilities[probabilities > threshold]
            
            # Sort by probability
            sorted_indices = np.argsort(significant_probs)[::-1]
            change_points = []
            
            for idx in sorted_indices:
                tau_idx = int(significant_taus[idx])
                prob = float(significant_probs[idx])
                
                if self.dates is not None and tau_idx < len(self.dates):
                    date = self.dates[tau_idx]
                    change_points.append({
                        'index': tau_idx,
                        'date': date.strftime('%Y-%m-%d'),
                        'probability': prob,
                        'price_at_change': float(self.data[tau_idx]) if tau_idx < len(self.data) else None
                    })
            
            self.results['change_points'] = change_points
            self.results['n_change_points'] = len(change_points)
            
            logger.info(f"Identified {len(change_points)} significant change points")
            
            return change_points
            
        except Exception as e:
            logger.error(f"Error identifying change points: {str(e)}")
            raise
    
    def quantify_impacts(self) -> Dict:
        """
        Quantify impacts before/after change points
        
        Returns:
            Dictionary with impact measurements
        """
        if 'change_points' not in self.results:
            self.identify_change_points()
        
        impacts = []
        
        for cp in self.results['change_points']:
            idx = cp['index']
            
            if idx > 30 and idx < len(self.data) - 30:  # Ensure enough data
                # Prices before and after (30 days window)
                before_prices = self.data[max(0, idx-30):idx]
                after_prices = self.data[idx:min(len(self.data), idx+30)]
                
                # Statistics
                before_mean = float(np.mean(before_prices))
                after_mean = float(np.mean(after_prices))
                percent_change = ((after_mean - before_mean) / before_mean) * 100
                
                impacts.append({
                    'change_point': cp,
                    'before_mean': before_mean,
                    'after_mean': after_mean,
                    'absolute_change': after_mean - before_mean,
                    'percent_change': percent_change,
                    'volatility_before': float(np.std(before_prices)),
                    'volatility_after': float(np.std(after_prices))
                })
        
        self.results['impacts'] = impacts
        
        # Save results
        self.save_results('change_point_results.json')
        
        return impacts
    
    def save_results(self, output_path: str):
        """Save model results to JSON"""
        try:
            # Convert numpy types to Python native types
            def convert_types(obj):
                if isinstance(obj, (np.integer, np.floating)):
                    return float(obj)
                elif isinstance(obj, np.ndarray):
                    return obj.tolist()
                elif isinstance(obj, pd.Timestamp):
                    return obj.strftime('%Y-%m-%d')
                return obj
            
            serializable_results = {}
            for key, value in self.results.items():
                if isinstance(value, (list, dict)):
                    serializable_results[key] = json.loads(
                        json.dumps(value, default=convert_types)
                    )
                else:
                    serializable_results[key] = convert_types(value)
            
            with open(output_path, 'w') as f:
                json.dump(serializable_results, f, indent=2)
            
            logger.info(f"Results saved to {output_path}")
            
        except Exception as e:
            logger.error(f"Error saving results: {str(e)}")
    
    def plot_results(self, save_path: Optional[str] = None):
        """Generate comprehensive visualization of results"""
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        
        # Plot 1: Data with change points
        axes[0, 0].plot(self.dates, self.data, alpha=0.7, label='Price')
        
        if 'change_points' in self.results:
            for cp in self.results['change_points']:
                if cp['probability'] > 0.8:
                    idx = cp['index']
                    axes[0, 0].axvline(x=self.dates[idx], color='red', 
                                     alpha=0.5, linestyle='--')
        
        axes[0, 0].set_title('Brent Oil Prices with Change Points')
        axes[0, 0].set_xlabel('Date')
        axes[0, 0].set_ylabel('Price')
        axes[0, 0].legend()
        axes[0, 0].grid(True, alpha=0.3)
        
        # Plot 2: Posterior distribution of tau
        if self.trace is not None:
            tau_samples = self.trace.posterior['tau'].values.flatten()
            axes[0, 1].hist(tau_samples, bins=50, density=True, alpha=0.7)
            axes[0, 1].set_title('Posterior Distribution of Change Point')
            axes[0, 1].set_xlabel('Time Index')
            axes[0, 1].set_ylabel('Density')
            axes[0, 1].grid(True, alpha=0.3)
        
        # Plot 3: Trace plot
        if self.trace is not None:
            az.plot_trace(self.trace, var_names=['tau', 'mu1', 'mu2'], 
                         ax=axes[1, :])
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight')
            logger.info(f"Plot saved to {save_path}")
        
        plt.show()