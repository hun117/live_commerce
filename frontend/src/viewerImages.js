import p1 from './assets/viewer/p1.webp'
import p2 from './assets/viewer/p2.webp'
import p3 from './assets/viewer/p3.webp'
import p4 from './assets/viewer/p4.webp'
import p5 from './assets/viewer/p5.webp'
import p6 from './assets/viewer/p6.webp'
import p7 from './assets/viewer/p7.webp'
import p8 from './assets/viewer/p8.webp'

const seedPhotos = [p1, p2, p3, p4, p5, p6, p7, p8]

export function viewerImage(url) {
  const seed = /^\/mock\/p([1-8])\.svg$/.exec(url)
  return seed ? seedPhotos[Number(seed[1]) - 1] : url
}
