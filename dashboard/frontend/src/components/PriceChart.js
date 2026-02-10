import React, { useState, useEffect } from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

const PriceChart = ({ data, events, changePoints }) => {
  const [selectedEvent, setSelectedEvent] = useState(null);
  const [showChangePoints, setShowChangePoints] = useState(true);
  const [showEvents, setShowEvents] = useState(true);

  // Format data for chart
  const chartData = data.map(item => ({
    date: new Date(item.Date).toLocaleDateString(),
    price: item.Price,
    returns: item.Returns || 0
  }));

  return (
    <div className="price-chart-container">
      <div className="chart-controls">
        <label>
          <input
            type="checkbox"
            checked={showChangePoints}
            onChange={(e) => setShowChangePoints(e.target.checked)}
          />
          Show Change Points
        </label>
        <label>
          <input
            type="checkbox"
            checked={showEvents}
            onChange={(e) => setShowEvents(e.target.checked)}
          />
          Show Events
        </label>
        <select 
          onChange={(e) => setSelectedEvent(e.target.value)}
          className="event-selector"
        >
          <option value="">Select Event</option>
          {events.map(event => (
            <option key={event.event_id} value={event.event_id}>
              {event.event_name}
            </option>
          ))}
        </select>
      </div>

      <ResponsiveContainer width="100%" height={500}>
        <LineChart data={chartData}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis 
            dataKey="date" 
            angle={-45}
            textAnchor="end"
            height={80}
          />
          <YAxis 
            yAxisId="left"
            label={{ value: 'Price (USD)', angle: -90, position: 'insideLeft' }}
          />
          <YAxis 
            yAxisId="right" 
            orientation="right"
            label={{ value: 'Returns', angle: 90, position: 'insideRight' }}
          />
          
          <Tooltip 
            formatter={(value, name) => [
              name === 'price' ? `$${value.toFixed(2)}` : value.toFixed(4),
              name === 'price' ? 'Price' : 'Returns'
            ]}
            labelFormatter={(label) => `Date: ${label}`}
          />
          
          <Legend />
          
          <Line
            yAxisId="left"
            type="monotone"
            dataKey="price"
            stroke="#8884d8"
            strokeWidth={2}
            dot={false}
            name="Brent Oil Price"
          />
          
          {showChangePoints && changePoints.map((cp, index) => (
            <Line
              key={`cp-${index}`}
              yAxisId="left"
              type="step"
              data={[
                { date: cp.date, price: cp.price_at_change },
                { date: cp.date, price: null }
              ]}
              stroke="#ff0000"
              strokeWidth={1}
              strokeDasharray="5 5"
              dot={{ r: 4 }}
              name="Change Point"
              hideInLegend={index > 0}
            />
          ))}
          
          {showEvents && selectedEvent && events
            .filter(e => e.event_id === selectedEvent)
            .map(event => (
              <Line
                key={event.event_id}
                yAxisId="left"
                type="step"
                data={[
                  { date: event.event_date, price: null },
                  { date: event.event_date, price: 150 }
                ]}
                stroke="#00ff00"
                strokeWidth={2}
                name={event.event_name}
              />
            ))}
        </LineChart>
      </ResponsiveContainer>

      <div className="chart-stats">
        <div className="stat-item">
          <span className="stat-label">Current Price:</span>
          <span className="stat-value">
            ${chartData[chartData.length - 1]?.price?.toFixed(2) || 'N/A'}
          </span>
        </div>
        <div className="stat-item">
          <span className="stat-label">Change Points:</span>
          <span className="stat-value">{changePoints.length}</span>
        </div>
        <div className="stat-item">
          <span className="stat-label">Events:</span>
          <span className="stat-value">{events.length}</span>
        </div>
      </div>
    </div>
  );
};

export default PriceChart;