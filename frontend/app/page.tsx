"use client"

import Image from "next/image";
import { LineChart } from '@mui/x-charts/LineChart';
import { Select, MenuItem, FormControl, InputLabel } from '@mui/material';
import {useState, useEffect} from 'react';

// If your data is stored in an array of objects, you can use the dataset helper prop. It accepts an array of objects such as dataset={[{x: 1, y: 32}, {x: 2, y: 41}, ...]}.

// You can reuse this data when defining the series and axes by using the dataKey property. For example, xAxis={[{ dataKey: 'x' }]} or series={[{ dataKey: 'y' }]}.

export default function Home() {

  const [geo, setGeo] = useState('Toronto, Ontario')
  const [housingIdxGeoList, setHousingIdxGeoList] = useState([])
  const [dates, setDates] = useState([])
  const [indexes, setIndexes] = useState([])
  const [csrfReady, setCsrfReady] = useState(false)
  const [loading, setLoading] = useState(true);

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

  async function getGeo() {
      
      setLoading(true)
      try {

        const response = await fetch('http://localhost:8000/views/get_housing_geo/', {
          method: "GET",
        })

        if (!response.ok) {
          throw new Error(`HTTP error: ${response.status}`);
        }
        
        const data = await response.json()
        setHousingIdxGeoList(data.housingIdxGeoList)
        console.log("retrieved getGeo")

      } catch(err) {
        console.error(err);
      }
      setLoading(false)
    }

  async function getHousing() {
    setLoading(true)
    try {

      const csrfToken = getCookie('csrftoken');

      if (!csrfToken) {
        throw new Error("CSRF token not found");
      }

      const response = await fetch('http://localhost:8000/views/get_housing/', {
        method: "POST",
        credentials: 'include',
        headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": csrfToken,
        },
        body: JSON.stringify({ geo: geo })
      })

      if (!response.ok) {
        throw new Error(`HTTP error: ${response.status}`);
      }
      
      const data = await response.json()
      setGeo(data.geo)
      setDates(data.dates)
      setIndexes(data.indexes)
      console.log("retrieved getHousing")

    } catch(err) {
      console.error(err);
    } finally {
      setLoading(false)
    }

  }

  async function startup() {

    try {
      await getCsrf()
      setCsrfReady(true)
      await getGeo()
    } catch(err) {
      console.error(err);
    }
  }

  useEffect(() => {
    startup()
  }, [])

  useEffect(() => {
    if (!csrfReady) return
    getHousing()
  }, [geo, csrfReady])

  return (
    <div>
      <main>

        <FormControl>
          <InputLabel>Select Region</InputLabel>
          <Select
              value={geo}
              label="Geography"
              onChange={(e) => setGeo(e.target.value)}
          >
            {
            housingIdxGeoList.map((item) => (
              <MenuItem key={item} value={item}>{item}</MenuItem>
            ))}
          </Select>
        </FormControl>

        <p>{geo}</p>
        <LineChart
          xAxis={[{ 
            data: dates,
            scaleType: 'point',
          }]}
          series={[
            {
              data: indexes, //each line graph expects just an arr of data
              label: 'Housing Indexes'
            },
          ]}
          height={300}
        />
      </main>
    </div>
  );
}
