import { useState } from 'react';
import axios from 'axios';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

// TypeScript interfaces matching our FastAPI Pydantic models exactly
interface DataPoint {
  datetime: string;
  temperature: number | null;
  pressure: number | null;
  wind_speed: number | null;
}

interface StationResult {
  station: string;
  data: DataPoint[];
}

interface WeatherResponse {
  aggregation: string;
  results: StationResult[];
}

function App() {
  const [data, setData] = useState<WeatherResponse | null>(null);
  const [loading, setLoading] = useState(false);

  const fetchData = async () => {
    setLoading(true);
    try {
      // Call our local FastAPI backend
      const response = await axios.get('http://127.0.0.1:8000/weather', {
        params: {
          start: '2023-12-01T00:00:00',
          end: '2023-12-02T00:00:00',
          station: ['89064'],
          aggregation: 'hourly'
        },
        paramsSerializer: { indexes: null }
      });
      setData(response.data);
    } catch (error) {
      console.error("Error fetching data:", error);
      alert("Failed to fetch data. Is the backend running?");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ padding: '2rem', fontFamily: 'Arial, sans-serif', maxWidth: '1000px', margin: '0 auto' }}>
      <h1 style={{ color: '#1a202c' }}>Axpo Antarctic Weather Dashboard</h1>
      <p style={{ color: '#718096' }}>Visualizing historical data from Juan Carlos I Station</p>

      <button
        onClick={fetchData}
        disabled={loading}
        style={{
          padding: '12px 24px',
          fontSize: '16px',
          backgroundColor: '#3182ce',
          color: 'white',
          border: 'none',
          borderRadius: '6px',
          cursor: 'pointer',
          marginBottom: '2rem'
        }}
      >
        {loading ? 'Fetching Data...' : 'Fetch Hourly Data (Dec 1, 2023)'}
      </button>

      {data && (
        <div>
          <h2 style={{ color: '#2d3748' }}>Station: {data.results[0].station}</h2>
          <p style={{ color: '#4a5568' }}>Aggregation: <strong>{data.aggregation}</strong> | Data Points: {data.results[0].data.length}</p>

          <ResponsiveContainer width="100%" height={400}>
            <LineChart data={data.results[0].data}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis
                dataKey="datetime"
                tick={{ fontSize: 10 }}
                angle={-45}
                textAnchor="end"
                height={80}
              />
              <YAxis />
              <Tooltip />
              <Legend />
              <Line type="monotone" dataKey="temperature" stroke="#e53e3e" name="Temp (°C)" strokeWidth={2} />
              <Line type="monotone" dataKey="pressure" stroke="#3182ce" name="Pressure (hPa)" strokeWidth={2} />
              <Line type="monotone" dataKey="wind_speed" stroke="#38a169" name="Wind (m/s)" strokeWidth={2} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      )}
    </div>
  );
}

export default App;