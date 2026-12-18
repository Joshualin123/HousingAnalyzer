"use client"

import { LineChart } from '@mui/x-charts/LineChart';
import { Select, MenuItem, FormControl, InputLabel, Box, Container, Paper, Stack, Typography, CircularProgress } from '@mui/material';
import { useState, useEffect } from 'react';
import {HousingIndexState} from './data/housingIdxInterface'
import Loading from './loading';

export default function Home() {

  // Housing Index Graph States

  const [housingIdxData, setHousingIdxData] = useState<HousingIndexState>({
    geo: '',
    geoList: [],
    type: '',
    typeList: [],
    dates: [],
    indexes: [],
    loading: false
  });

  
  const [csrfReady, setCsrfReady] = useState(false)
  const [startupLoading, setStartupLoading] = useState(true);

  function getCookie(name:string) {
    const cookies = document.cookie.split(';');

    for (const cookie of cookies) {
      const [key, value] = cookie.trim().split('=');

      if (key === name) {
        return decodeURIComponent(value);
      }
    }

    return null;
  }

  async function getCsrf() {
    const response = await fetch(
      'http://localhost:8000/get_csrf/',
      {
        credentials: 'include'
      }
    );

    if (!response.ok) {
      throw new Error("Failed to retrieve CSRF cookie");
    }
  }

  async function getHousingIdxGeo() {
      
    try {

      const response = await fetch('http://localhost:8000/views/get_housing_idx_geo/', {
        method: "GET",
      })

      if (!response.ok) {
        throw new Error(`HTTP error: ${response.status}`);
      }
      
      const data = await response.json()
      setHousingIdxData((prev) => ({
        ...prev,
        geoList: data.geoList
      }))
      console.log("retrieved getGeo")

    } catch(err) {
      console.error(err);
    }
    
  }

  async function getHousingIdxType() {
      
    try {

      const response = await fetch('http://localhost:8000/views/get_housing_idx_type/', {
        method: "GET",
      })

      if (!response.ok) {
        throw new Error(`HTTP error: ${response.status}`);
      }
      
      const data = await response.json()
      setHousingIdxData((prev) => ({
        ...prev,
        typeList: data.typeList
      }))
      console.log("retrieved idx types")

    } catch(err) {
      console.error(err);
    }
    
  }

  async function getHousingIdx() {
    setHousingIdxData((prev) => ({
      ...prev,
      housingLoading: true
    }))
    try {

      const csrfToken = getCookie('csrftoken');

      if (!csrfToken) {
        throw new Error("CSRF token not found");
      }

      const response = await fetch('http://localhost:8000/views/get_housing_idx/', {
        method: "POST",
        credentials: 'include',
        headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": csrfToken,
        },
        body: JSON.stringify({ geo: housingIdxData.geo, type: housingIdxData.type })
      })

      if (!response.ok) {
        throw new Error(`HTTP error: ${response.status}`);
      }
      
      const data = await response.json()
      setHousingIdxData((prev) => ({
      ...prev,
      dates: data.dates,
      indexes: data.indexes
    }))

      console.log("retrieved getHousingIdx")

    } catch(err) {
      console.error(err);
    } finally {
      setHousingIdxData((prev) => ({
        ...prev,
        housingLoading: false
      }))
    }
    
  }

  async function startup() {

    setStartupLoading(true)
    try {
      await getCsrf()
      setCsrfReady(true)
      await Promise.all([
        getHousingIdxGeo(),
        getHousingIdxType()
      ])

      setHousingIdxData((prev) => ({
        ...prev,
        geo: "Toronto, Ontario",
        type: "Total (house and land)"
      }))

    } catch(err) {
      console.error(err);
    } finally {
      setStartupLoading(false)
    }
  }

  // run on mount
  useEffect(() => {
    startup()
  }, [])

  // update graph when user changes parameters
  useEffect(() => {
    if (!csrfReady || !housingIdxData.geo || !housingIdxData.type) return
    getHousingIdx()
  }, [housingIdxData.geo, housingIdxData.type, csrfReady])

  // loading page when loading is true
  if (startupLoading) {
    return <Loading />
  }
  
  // else app
  return (
    <Box component="main" sx={{ minHeight: "100vh", py: 5 }}>
      <Container maxWidth="md">

        <Typography
          variant="h4"
          component="h1"
          sx={{ fontWeight: 700, color: "#1e293b" }}
        >
          Housing Analyzer
        </Typography>

        <Typography variant="body1" sx={{ color: "#64748b", mb: 3 }}>
          Housing price index by region and index type.
        </Typography>

        <Paper elevation={2} sx={{ p: 3, borderRadius: 3, mb: 3 }}>
          <Stack direction={{ xs: "column", sm: "row" }} spacing={2}>
            <FormControl fullWidth>
              <InputLabel id="geo-label">Region</InputLabel>
              <Select
                  labelId="geo-label"
                  id="geo-select"
                  value={housingIdxData.geo}
                  label="Region"
                  onChange={(e) => setHousingIdxData((prev) => ({...prev, geo: e.target.value}))}
              >
                {
                housingIdxData.geoList.map((item) => (
                  <MenuItem key={item} value={item}>{item}</MenuItem>
                ))
                }
              </Select>
            </FormControl>

            <FormControl fullWidth>
              <InputLabel id="type-label">Index Type</InputLabel>
              <Select
                  labelId="type-label"
                  id="type-select"
                  value={housingIdxData.type}
                  label="Index Type"
                  onChange={(e) => setHousingIdxData((prev) => ({...prev, type: e.target.value}))}
              >
                {
                housingIdxData.typeList.map((item) => (
                  <MenuItem key={item} value={item}>{item}</MenuItem>
                ))
                }
              </Select>
            </FormControl>
          </Stack>
        </Paper>

        <Paper elevation={2} sx={{ p: 3, borderRadius: 3 }}>
          <Stack direction="row" spacing={1} sx={{ alignItems: "baseline", mb: 2 }}>
            <Typography variant="h6" component="h2" sx={{ fontWeight: 600 }}>
              {housingIdxData.geo}
            </Typography>
            <Typography variant="body2" sx={{ color: "#64748b" }}>
              {housingIdxData.type}
            </Typography>
          </Stack>

          {housingIdxData.loading ? (
            <Box
              sx={{
                display: "flex",
                flexDirection: "column",
                alignItems: "center",
                justifyContent: "center",
                gap: 1.5,
                height: 400,
                color: "#64748b",
              }}
            >
              <CircularProgress size={36} />
              <Typography variant="body2">Loading chart...</Typography>
            </Box>
          ) : (
            <LineChart
              xAxis={[{
                data: housingIdxData.dates,
                scaleType: 'point',
              }]}
              series={[
                {
                  data: housingIdxData.indexes, //each line graph expects just an arr of data
                  label: 'Housing Indexes'
                },
              ]}
              height={400}
            />
          )}
        </Paper>

      </Container>
    </Box>
  );
}
