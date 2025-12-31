import React, { useEffect, useState } from 'react';
import {
    Grid, Paper, Typography, Box, Card, CardContent,
    Table, TableBody, TableCell, TableHead, TableRow, Chip
} from '@mui/material';
import {
    LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
    BarChart, Bar, Legend
} from 'recharts';
import axios from 'axios';

const API_BASE = '/api';

export default function Dashboard() {
    const [stats, setStats] = useState(null);
    const [graphData, setGraphData] = useState(null);
    const [alerts, setAlerts] = useState([]);

    useEffect(() => {
        const fetchData = async () => {
            try {
                const statsRes = await axios.get(`${API_BASE}/stats`);
                setStats(statsRes.data);

                const graphRes = await axios.get(`${API_BASE}/graph-data`);
                setGraphData(graphRes.data);

                const alertsRes = await axios.get(`${API_BASE}/alerts?limit=5`);
                setAlerts(alertsRes.data);
            } catch (error) {
                console.error("Error fetching data", error);
            }
        };
        fetchData();
    }, []);

    if (!stats) return <Typography>Loading Dashboard...</Typography>;

    return (
        <Box>
            <Typography variant="h4" sx={{ mb: 4, fontWeight: 'bold', color: '#333' }}>
                AML Compliance Dashboard
            </Typography>

            <Grid container spacing={3} sx={{ mb: 4 }}>
                <Grid item xs={12} md={3}>
                    <Card sx={{ borderLeft: '5px solid #1976d2' }}>
                        <CardContent>
                            <Typography color="textSecondary" gutterBottom>Total Transactions</Typography>
                            <Typography variant="h4">{stats.total_transactions.toLocaleString()}</Typography>
                        </CardContent>
                    </Card>
                </Grid>
                <Grid item xs={12} md={3}>
                    <Card sx={{ borderLeft: '5px solid #2e7d32' }}>
                        <CardContent>
                            <Typography color="textSecondary" gutterBottom>Total Volume (USD)</Typography>
                            <Typography variant="h4">${stats.total_volume.toLocaleString()}</Typography>
                        </CardContent>
                    </Card>
                </Grid>
                <Grid item xs={12} md={3}>
                    <Card sx={{ borderLeft: '5px solid #ed6c02' }}>
                        <CardContent>
                            <Typography color="textSecondary" gutterBottom>Total Alerts</Typography>
                            <Typography variant="h4">{stats.total_alerts}</Typography>
                        </CardContent>
                    </Card>
                </Grid>
                <Grid item xs={12} md={3}>
                    <Card sx={{ borderLeft: '5px solid #d32f2f' }}>
                        <CardContent>
                            <Typography color="textSecondary" gutterBottom>High Risk Alerts</Typography>
                            <Typography variant="h4">{stats.high_risk_alerts}</Typography>
                        </CardContent>
                    </Card>
                </Grid>
            </Grid>

            <Grid container spacing={3} sx={{ mb: 4 }}>
                <Grid item xs={12} md={8}>
                    <Paper sx={{ p: 2, height: 350 }}>
                        <Typography variant="h6" gutterBottom>Transaction Volume (30 Days)</Typography>
                        <ResponsiveContainer width="100%" height="90%">
                            <LineChart data={graphData?.volume_by_date || []}>
                                <CartesianGrid strokeDasharray="3 3" />
                                <XAxis dataKey="date" />
                                <YAxis />
                                <Tooltip />
                                <Line type="monotone" dataKey="amount" stroke="#8884d8" />
                            </LineChart>
                        </ResponsiveContainer>
                    </Paper>
                </Grid>
                <Grid item xs={12} md={4}>
                    <Paper sx={{ p: 2, height: 350 }}>
                        <Typography variant="h6" gutterBottom>Alerts by Type</Typography>
                        <ResponsiveContainer width="100%" height="90%">
                            <BarChart data={graphData?.alerts_by_type || []}>
                                <CartesianGrid strokeDasharray="3 3" />
                                <XAxis dataKey="alert_type" />
                                <YAxis />
                                <Tooltip />
                                <Bar dataKey="count" fill="#82ca9d" />
                            </BarChart>
                        </ResponsiveContainer>
                    </Paper>
                </Grid>
            </Grid>

            <Paper sx={{ p: 2 }}>
                <Typography variant="h6" gutterBottom>Recent High Priority Alerts</Typography>
                <Table>
                    <TableHead>
                        <TableRow>
                            <TableCell>Time</TableCell>
                            <TableCell>Type</TableCell>
                            <TableCell>Severity</TableCell>
                            <TableCell>Amount</TableCell>
                            <TableCell>Merchant</TableCell>
                            <TableCell>Status</TableCell>
                        </TableRow>
                    </TableHead>
                    <TableBody>
                        {alerts.map((row) => (
                            <TableRow key={row.alert_id}>
                                <TableCell>{new Date(row.created_at).toLocaleDateString()}</TableCell>
                                <TableCell>{row.alert_type}</TableCell>
                                <TableCell>
                                    <Chip
                                        label={row.severity}
                                        color={row.severity === 'HIGH' ? 'error' : 'warning'}
                                        size="small"
                                    />
                                </TableCell>
                                <TableCell>${row.amount?.toLocaleString()}</TableCell>
                                <TableCell>{row.merchant}</TableCell>
                                <TableCell>{row.status}</TableCell>
                            </TableRow>
                        ))}
                    </TableBody>
                </Table>
            </Paper>
        </Box>
    );
}
