"""
Enhanced Data Loader with Error Handling and Reusability
"""
import pandas as pd
import numpy as np
from datetime import datetime
import logging
from typing import Tuple, Optional, Dict
import json

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DataLoader:
    """Robust data loader for Brent oil prices with error handling"""
    
    def __init__(self, data_path: str = None, events_path: str = None):
        """
        Initialize data loader with paths
        
        Args:
            data_path: Path to Brent oil price data
            events_path: Path to geopolitical events data
        """
        self.data_path = data_path
        self.events_path = events_path
        self.data = None
        self.events = None
        
    def load_oil_data(self, generate_if_missing: bool = True) -> pd.DataFrame:
        """
        Load or generate Brent oil price data with robust error handling
        
        Args:
            generate_if_missing: If True, generate synthetic data if file not found
            
        Returns:
            DataFrame with date and price columns
        """
        try:
            if self.data_path:
                logger.info(f"Loading data from {self.data_path}")
                self.data = pd.read_csv(self.data_path)
                
                # Validate required columns
                required_cols = ['Date', 'Price']
                if not all(col in self.data.columns for col in required_cols):
                    raise ValueError(f"Missing required columns. Expected: {required_cols}")
                
                # Convert date column
                self.data['Date'] = pd.to_datetime(self.data['Date'], errors='coerce')
                
                # Handle missing dates
                if self.data['Date'].isnull().any():
                    logger.warning(f"Found {self.data['Date'].isnull().sum()} invalid dates")
                    self.data = self.data.dropna(subset=['Date'])
                
                # Sort by date
                self.data = self.data.sort_values('Date').reset_index(drop=True)
                
                logger.info(f"Successfully loaded {len(self.data)} records")
                
            elif generate_if_missing:
                logger.info("No data path provided, generating synthetic data")
                self.data = self._generate_synthetic_data()
                
        except FileNotFoundError:
            logger.error(f"Data file not found at {self.data_path}")
            if generate_if_missing:
                logger.info("Generating synthetic data instead")
                self.data = self._generate_synthetic_data()
            else:
                raise
        except Exception as e:
            logger.error(f"Error loading data: {str(e)}")
            raise
            
        return self.data
    
    def load_events_data(self) -> pd.DataFrame:
        """
        Load geopolitical events data
        
        Returns:
            DataFrame with event information
        """
        try:
            if self.events_path:
                logger.info(f"Loading events from {self.events_path}")
                self.events = pd.read_csv(self.events_path)
                
                # Validate and convert date
                if 'event_date' in self.events.columns:
                    self.events['event_date'] = pd.to_datetime(
                        self.events['event_date'], errors='coerce'
                    )
                
                logger.info(f"Loaded {len(self.events)} events")
            else:
                logger.info("No events path provided, loading default events")
                self.events = self._load_default_events()
                
        except Exception as e:
            logger.error(f"Error loading events: {str(e)}")
            self.events = self._load_default_events()
            
        return self.events
    
    def _generate_synthetic_data(self) -> pd.DataFrame:
        """Generate realistic synthetic Brent oil prices"""
        logger.info("Generating synthetic Brent oil data (1987-2022)")
        
        dates = pd.date_range(start='1987-05-20', end='2022-09-30', freq='D')
        n = len(dates)
        np.random.seed(42)
        
        # Create realistic price pattern
        time_idx = np.arange(n)
        
        # Components
        trend = np.linspace(20, 100, n)
        cycle = 20 * np.sin(2 * np.pi * time_idx / (365 * 7))
        seasonal = 5 * np.sin(2 * np.pi * time_idx / 365)
        noise = np.cumsum(np.random.randn(n) * 0.5)
        
        # Combine
        prices = trend + cycle + seasonal + noise
        prices = np.abs(prices) + 10
        
        # Add event shocks
        shocks = {
            '1990-08-02': 25, '2003-03-20': 30, '2008-09-15': -40,
            '2014-06-01': -25, '2016-01-01': 20, '2020-03-06': -35,
            '2022-02-24': 40
        }
        
        for date_str, shock in shocks.items():
            idx = np.where(dates == pd.Timestamp(date_str))[0]
            if len(idx) > 0:
                duration = 60
                for i in range(duration):
                    if idx[0] + i < n:
                        decay = np.exp(-i/15)
                        prices[idx[0] + i] += shock * decay
        
        df = pd.DataFrame({'Date': dates, 'Price': prices})
        logger.info(f"Generated {len(df)} synthetic records")
        
        return df
    
    def _load_default_events(self) -> pd.DataFrame:
        """Load default geopolitical events"""
        events = [
            {'event_date': '1990-08-02', 'event_name': 'Gulf War', 'type': 'war'},
            {'event_date': '2003-03-20', 'event_name': 'Iraq War', 'type': 'war'},
            {'event_date': '2008-09-15', 'event_name': 'Lehman Collapse', 'type': 'economic'},
            {'event_date': '2014-06-01', 'event_name': 'OPEC No Cut', 'type': 'opec'},
            {'event_date': '2016-01-01', 'event_name': 'OPEC Cuts', 'type': 'opec'},
            {'event_date': '2020-03-06', 'event_name': 'OPEC+ Price War', 'type': 'opec'},
            {'event_date': '2022-02-24', 'event_name': 'Russia-Ukraine War', 'type': 'war'}
        ]
        
        return pd.DataFrame(events)
    
    def save_processed_data(self, output_path: str, data: pd.DataFrame = None):
        """Save processed data with validation"""
        try:
            data_to_save = data if data is not None else self.data
            
            if data_to_save is None:
                raise ValueError("No data to save")
            
            # Ensure directory exists
            from pathlib import Path
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            
            # Save to CSV
            data_to_save.to_csv(output_path, index=False)
            logger.info(f"Data saved to {output_path}")
            
        except Exception as e:
            logger.error(f"Error saving data: {str(e)}")
            raise
    
    def validate_data(self) -> Dict[str, bool]:
        """Validate data quality"""
        validation_results = {
            'has_data': False,
            'date_range_valid': False,
            'no_missing_prices': False,
            'positive_prices': False,
            'date_monotonic': False
        }
        
        if self.data is None:
            return validation_results
        
        validation_results['has_data'] = len(self.data) > 0
        
        # Check date range
        if len(self.data) > 0:
            date_range = self.data['Date'].max() - self.data['Date'].min()
            validation_results['date_range_valid'] = date_range.days > 365  # At least 1 year
        
        # Check missing prices
        validation_results['no_missing_prices'] = not self.data['Price'].isnull().any()
        
        # Check positive prices
        validation_results['positive_prices'] = (self.data['Price'] > 0).all()
        
        # Check monotonic dates
        validation_results['date_monotonic'] = self.data['Date'].is_monotonic_increasing
        
        return validation_results