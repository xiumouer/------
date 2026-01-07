<template>
  <section class="page visible">
    <WeatherBox :center="center" style="margin-bottom:16px" />
    <div class="grid grid-3">
      <div class="card">
        <h3>今日膳程</h3>
        <div class="kpi kpi-primary">{{kpi.orders}}</div>
        <div ref="chartEl" class="chart"></div>
      </div>
      <div class="card" style="grid-column: span 2; position: relative">
        <h3 class="ranking-title">骑士荣耀榜</h3>
        <button class="btn btn-sm btn-ghost card-action-top" @click="toggleOthers">{{ showAllOthers? '收起':'查看更多' }}</button>
        <div class="podium-layout">
          <div class="podium-box">
            <template v-if="perfTop.length">
              <div class="podium-new">
                <div class="col col-2">
                  <div class="cap-bar"></div>
                  <div class="pillar pillar-2"><span class="rank-num">2</span></div>
                  <div class="label">
                    <div class="avatar-circle">{{ initial(perfTop[1]?.rider) }}</div>
                    <div class="rider-name">{{ perfTop[1]?.rider }}</div>
                    <div class="rider-score">{{ (Number(perfTop[1]?.on_time_rate||0)*100).toFixed(1) }}%</div>
                  </div>
                </div>
                <div class="col col-1">
                  <div class="cap-bar"></div>
                  <div class="pillar pillar-1"><span class="rank-num">1</span></div>
                  <div class="label">
                    <div class="crown">👑</div>
                    <div class="avatar-circle main">{{ initial(perfTop[0]?.rider) }}</div>
                    <div class="rider-name">{{ perfTop[0]?.rider }}</div>
                    <div class="rider-score">{{ (Number(perfTop[0]?.on_time_rate||0)*100).toFixed(1) }}%</div>
                  </div>
                </div>
                <div class="col col-3">
                  <div class="cap-bar"></div>
                  <div class="pillar pillar-3"><span class="rank-num">3</span></div>
                  <div class="label">
                    <div class="avatar-circle">{{ initial(perfTop[2]?.rider) }}</div>
                    <div class="rider-name">{{ perfTop[2]?.rider }}</div>
                    <div class="rider-score">{{ (Number(perfTop[2]?.on_time_rate||0)*100).toFixed(1) }}%</div>
                  </div>
                </div>
                <div class="base-bar"></div>
              </div>
            </template>
            <template v-else>
              <div class="empty-data">暂无数据</div>
            </template>
          </div>
          <div class="podium-right">
            <div v-if="visibleOthers.length===0" class="others-empty">暂无其他骑手</div>
            <div v-for="(r,i) in visibleOthers" :key="r.rider" class="other-item">
              <span class="other-name">{{ i+4 }}. {{ r.rider }}</span>
              <span class="other-metric">准时率 {{ (Number(r.on_time_rate||0)*100).toFixed(0) }}%</span>
            </div>
          </div>
        </div>
      </div>
    </div>
    <div class="card full">
      <h3>城市脉动</h3>
      <div class="chart" style="height:360px">
        <MapView :center="center" :riders="riders" :alerts="alerts" @center-changed="$emit('center-changed', $event)" />
      </div>
    </div>
  </section>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue';
import * as echarts from 'echarts';
import { fetchJSONRetry } from '../services/api';
import WeatherBox from '../components/WeatherBox.vue';
import MapView from '../components/MapView.vue';

type LngLat = [number, number];
const props = defineProps<{ center: LngLat; riders: {name:string;pos:LngLat}[]; alerts: {key:string;pos:LngLat}[]; overview?: any }>();
defineEmits<{(e:'center-changed', center: LngLat): void}>();

const chartEl = ref<HTMLDivElement|null>(null);
const kpi = ref({orders: 0, onlineRiders: 0, alerts: 0, onlineRidersChange: 0});
const perfTop = ref<any[]>([]);
const perfOthers = ref<any[]>([]);
const showAllOthers = ref(false);
const otherLimit = 6;
const visibleOthers = computed(()=> showAllOthers.value ? perfOthers.value : perfOthers.value.slice(0, otherLimit));
const onlineChange = computed(()=>{
  const v = Math.round((kpi.value.onlineRidersChange || 0)*1000)/10;
  const sign = v>0?'+':'';
  return sign + v + '%';
});
function initial(name:string){ return String(name||'').slice(0,1); }
function barClass(i:number){ return i===0? 'bar-1' : (i===1? 'bar-2' : 'bar-3'); }
function toggleOthers(){ showAllOthers.value = !showAllOthers.value; }

onMounted(()=>{
  const data = props.overview;
  const load = (data?: any)=>{
    try{
      if(data?.kpi){ kpi.value = data.kpi; }
      if(chartEl.value && data?.chart){
        const chart = echarts.init(chartEl.value);
        const color = {type:'linear',x:0,y:0,x2:1,y2:0,colorStops:[{offset:0,color:'#1A5FFF'},{offset:1,color:'#7A5CFA'}]};
        chart.setOption({
          animationDuration:700,
          animationDurationUpdate:300,
          animationEasing:'cubicOut',
          grid:{left:40,right:24,top:20,bottom:24,containLabel:true},
          tooltip:{trigger:'axis'},
          xAxis:{type:'category',boundaryGap:false,data:data.chart.labels||[]},
          yAxis:{type:'value',axisLabel:{margin:8}},
          series:[{name:'膳程量',type:'line',smooth:true,data:data.chart.orders||[],lineStyle:{width:3,color:color},areaStyle:{color:color}}]
        });
      }
    }catch(e){}
  };
  if(data){ load(data); } else { fetchJSONRetry<any>('overview.json').then(load).catch(()=>{}); }
  fetchJSONRetry<any[]>('performance.json').then(list=>{
    try{
      const res = Array.isArray(list)? list : [];
      perfTop.value = res.slice(0,3);
      perfOthers.value = res.slice(3);
    }catch(e){}
  }).catch(()=>{});
});
</script>

<style scoped>
.ranking-title{ margin-right:90px }
.card-action-top{ position:absolute; right:14px; top:14px }
.btn-ghost{ background:#fff; border:1px solid var(--border); color:#1c1f24 }
.btn-ghost:hover{ background:rgba(26,95,255,.08); border-color:var(--primary); color:var(--primary) }
.podium-layout {
  display: flex;
  gap: 32px;
  margin-top: 18px;
  align-items: stretch;
}
.podium-box {
  flex: 1;
  position: relative;
  min-height: 320px;
  margin-top: 12px;
}
.podium-right {
  width: 280px;
  display: flex;
  flex-direction: column;
  gap: 10px;
  padding: 12px;
  border: 1px solid rgba(233,236,239,.6);
  border-radius: 12px;
  min-height: 160px;
  background: #fff;
  box-shadow: 0 4px 12px rgba(10,23,78,.03);
}
.podium-new { 
  position: relative; 
  height: 220px; 
  display: flex; 
  justify-content: center; 
  align-items: flex-end; 
  gap: 16px; 
  margin-top: 60px;  
}
.col { 
  position: relative; 
  display: flex; 
  flex-direction: column; 
  align-items: center; 
  width: 90px;
  z-index: 2;
}
.pillar { 
  width: 100%; 
  border-radius: 16px; 
  box-shadow: 0 8px 20px rgba(184,134,11,.15); 
  display:flex; 
  align-items:center; 
  justify-content:center;
  margin-bottom: -16px; /* Allow overlap with base */
  position: relative;
  z-index: 2;
}
.pillar-1 { 
  height: 130px; 
  background: linear-gradient(135deg, #F4C430 0%, #F1B31C 100%); 
}
.pillar-2 { 
  height: 100px; 
  background: linear-gradient(135deg, #F3C04E 0%, #EAA036 100%); 
}
.pillar-3 { 
  height: 85px; 
  background: linear-gradient(135deg, #E5B35B 0%, #D49B45 100%); 
}
.rank-num { 
  font-weight: 800; 
  font-size: 28px; 
  color: #925F17; 
  text-shadow: 0 1px 0 rgba(255,255,255,0.4);
}
.cap-bar { 
  width: 60%; 
  height: 8px; 
  background: #DDAF37; 
  border-radius: 4px; 
  margin-bottom: 8px;
  opacity: 0.8;
}
.base-bar { 
  position:absolute; 
  left: 50%; 
  transform: translateX(-50%); 
  bottom: 56px; /* Positioned under pillars */
  width: 320px; 
  height: 14px; 
  background: linear-gradient(90deg, #E5B35B 0%, #F4C430 50%, #E5B35B 100%); 
  border-radius: 7px; 
  z-index: 1;
}

.label {
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-top: 24px; /* Space from pillar bottom */
  z-index: 3;
}

.avatar-circle {
  width: 48px;
  height: 48px;
  background: #fff;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  font-weight: 700;
  color: #555;
  border: 3px solid #fff;
  box-shadow: 0 4px 10px rgba(0,0,0,0.1);
  margin-bottom: 6px;
}
.avatar-circle.main {
  width: 58px;
  height: 58px;
  font-size: 18px;
  border-color: #FFD700;
  margin-top: -4px;
}
.rider-name { 
  font-size: 14px; 
  font-weight: 700; 
  color: #2C3E50; 
  margin-bottom: 2px;
}
.rider-score { 
  font-size: 13px; 
  color: #1A5FFF; 
  font-weight: 600; 
  font-family: 'DIN', sans-serif; 
}
.crown {
  position: absolute;
  top: -42px; /* Relative to label start */
  font-size: 24px;
  animation: float 2s ease-in-out infinite;
  z-index: 4;
}
.empty-data { color:#999; font-size:13px; text-align:center; padding-top:60px; }

.other-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 14px;
  border: 1px solid #EEF0F5;
  border-radius: 8px;
  background: #fff;
  transition: all 0.2s;
}
.other-item:hover {
  border-color: #DCE5FF;
  background: #F4F8FF;
  transform: translateX(2px);
}
.other-name { font-size: 13px; font-weight: 600; color: #333; }
.other-metric { 
  font-size: 12px; 
  color: #1A5FFF; 
  background: rgba(26,95,255,.08); 
  padding: 4px 10px; 
  border-radius: 99px; 
  font-weight: 500;
}
.others-empty { color: #999; font-size: 12px; padding: 20px; text-align: center; }

</style>
