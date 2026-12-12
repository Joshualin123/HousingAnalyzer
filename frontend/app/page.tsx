"use client"

import Image from "next/image";
import { LineChart } from '@mui/x-charts/LineChart';
import {useState, useEffect} from 'react';

// If your data is stored in an array of objects, you can use the dataset helper prop. It accepts an array of objects such as dataset={[{x: 1, y: 32}, {x: 2, y: 41}, ...]}.

// You can reuse this data when defining the series and axes by using the dataKey property. For example, xAxis={[{ dataKey: 'x' }]} or series={[{ dataKey: 'y' }]}.

export default function Home() {

  useEffect(() => {
    fetch('http://localhost:8000/views/test/')
    .then(res => res.json())
    .then(data => console.log(data));

  }, [])

  return (
    <div>
      <main>
        <LineChart
          xAxis={[{ data: [1, 2, 3, 5, 8, 10] }]}
          series={[
            {
              data: [2, 5.5, 2, 8.5, 1.5, 5],
            },
          ]}
          height={300}
        />
      </main>
    </div>
  );
}
