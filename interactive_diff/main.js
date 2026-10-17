function getAddressBox(element) {
  const box = element.getBoundingClientRect();

  return {
    left: box.left + scrollX,
    right: box.right + scrollX,
    top: box.top + scrollY,
    bottom: box.bottom + scrollY
  };
}

let selectedAddress = null;

const mainTable = document.getElementById("mainTable")
const toolWindow = document.getElementById('toolWindow');
const linkShowInOsmOrg = document.getElementById('linkShowInOsmOrg');
const linkAddNoteInOsmOrg = document.getElementById('linkAddNoteInOsmOrg');
const showCoordinatesInApp = document.getElementById('showCoordinatesInApp');
const linkLoadInJosm = document.getElementById('linkLoadInJosm');
const linkAddInJosm = document.getElementById('linkAddInJosm');
const ignoreMissingButtons = document.getElementById('ignoreMissingButtons');
const ignoreSurplusButtons = document.getElementById('ignoreSurplusButtons');
const customReasonButton = document.getElementById('customReasonButton');
const customReasonInput = document.getElementById('customReasonInput');
let primitiveReference = null;
let primitiveType = null;
let primitiveId = null;
let streetName = null;
let housenumber = null;
let exists = null;

function closeToolbox() {
  toolWindow.style.display = 'none';
  if (selectedAddress != null) {  // formerly selected address
    selectedAddress.removeAttribute('selected');
  }
  selectedAddress = null;
}

mainTable.addEventListener('click', e => {
  const clickedElement = document.elementFromPoint(e.clientX, e.clientY);
  if (selectedAddress != null) {  // formerly selected address
    selectedAddress.removeAttribute('selected');
  }
  if (clickedElement instanceof AddressMatch || clickedElement instanceof AddressMissing || clickedElement instanceof AddressSurplus) {
    selectedAddress = clickedElement;
    selectedAddress.setAttribute('selected', '');

    const estimatedWidth = 200;
    const addressBox = getAddressBox(selectedAddress);
    let totalWidth = window.innerWidth;
    if (addressBox.left + estimatedWidth > totalWidth && addressBox.right - estimatedWidth >= 0) {
      toolWindow.style.left = 'auto';
      toolWindow.style.right = (totalWidth - addressBox.right) + 'px';
    } else {
      toolWindow.style.left = addressBox.left + 'px';
      toolWindow.style.right = 'auto';
    }
    toolWindow.style.top = addressBox.bottom + 'px';
    toolWindow.style.display = 'block';
    if (selectedAddress instanceof AddressMatch || selectedAddress instanceof AddressSurplus) {
      primitiveReference = selectedAddress.getAttribute('p');
      primitiveType = primitiveReference.substring(0, 1);
      switch(primitiveType) {
        case "n":
          primitiveType = "node";
          break;
        case "w":
          primitiveType = "way";
          break;
        case "r":
          primitiveType = "relation";
          break;
      }
      primitiveId = primitiveReference.substring(1);

      linkLoadInJosm.removeAttribute("disabled")
    } else {
      linkLoadInJosm.setAttribute("disabled", "")
    }

    if (selectedAddress instanceof AddressMatch || selectedAddress instanceof AddressSurplus) {
      linkShowInOsmOrg.href = "https://www.openstreetmap.org/" + primitiveType + "/" + primitiveId;
    } else  {
      const [lat, lon] = getCoordinates();
      linkShowInOsmOrg.href = "https://www.openstreetmap.org/#map=19/" + lat + "/" + lon + "&layers=N";
    }
    if (selectedAddress instanceof AddressMatch || selectedAddress instanceof AddressMissing) {
      const [lat, lon] = getCoordinates();
      linkAddNoteInOsmOrg.href = "https://www.openstreetmap.org/note/new#map=19/" + lat + "/" + lon + "&layers=N";
      showCoordinatesInApp.href = "geo:" + lat + "," + lon + "?q=" + lat + "," + lon + "(" + selectedAddress.textContent + ")";
    }
    const streetNameElement = selectedAddress.parentElement/*table cell*/.parentElement/*table row*/.firstChild/*white space text*/.nextSibling/*street name cell*/;
    streetName = streetNameElement.textContent;
    housenumber = selectedAddress.textContent;
    exists = (selectedAddress instanceof AddressSurplus);

    // Matches cannot be ignored, so they get neither of the reason lists
    ignoreMissingButtons.style.display = (selectedAddress instanceof AddressMissing) ? 'block' : 'none';
    ignoreSurplusButtons.style.display = (selectedAddress instanceof AddressSurplus) ? 'block' : 'none';

    selectIgnoreReason();

  } else {
    closeToolbox();
  }
});

function getCoordinates() {
  const coordinates = selectedAddress.getAttribute('c').split(",");
  return [parseFloat(coordinates[0]), parseFloat(coordinates[1])];
}

function showInJosm() {
  if (selectedAddress == null)
    return;
  const [lat, lon] = getCoordinates();
  const request = new XMLHttpRequest();
  request.open("GET", "http://localhost:8111/load_and_zoom?left=" + (lon - 0.0006) + "&right=" + (lon + 0.0006) + "&top=" + (lat + 0.0004) + "&bottom=" + (lat - 0.0004));
  request.send();
}

function loadPrimitiveInJosm() {
  if (selectedAddress == null)
    return;
  const request = new XMLHttpRequest();
  request.open("GET", "http://localhost:8111/load_object?objects=" + primitiveReference + "&relation_members=true");
  request.send();
}

function addLatLonInJosm() {
  const [lat, lon] = getCoordinates();
  const request = new XMLHttpRequest();
  const query = "http://localhost:8111/add_node?lat=" + lat + "&lon=" + lon + "&addtags=addr:street=" + streetName + "|addr:housenumber=" + housenumber;
  request.open("GET", encodeURI(query));
  request.send();
}

function getCity() {
  const queryString = window.location.search;
  const urlParams = new URLSearchParams(queryString);
  return urlParams.get("place");
}

function sendRequestToServer(method, query) {
  return fetch("index.py/?place=" + getCity() + "&" + query, {method: "POST", cache: "no-cache"})
}

function requestIgnore(clickedReasonButton) {
  let reason;
  if (clickedReasonButton === customReasonButton) {
    reason = customReasonInput.value;
  } else {
    reason = clickedReasonButton.textContent;
  }
  exists = !(selectedAddress instanceof AddressMissing);
  void sendRequestToServer("POST", "query=ignore_address&street=" + streetName + "&housenumber=" + housenumber + "&exists=" + exists + "&reason=" + reason)

  selectedAddress.setAttribute('ignored', '');
  selectedAddress.setAttribute('reason', reason);
  selectIgnoreReason(reason);
}

function selectIgnoreReason() {
  const reason = selectedAddress.getAttribute('reason');
  const reasonButtons = toolWindow.querySelectorAll("button");
  let found = false;
  reasonButtons.forEach(button =>
    {
      if(button.textContent === reason) {
        button.setAttribute('selected', '');
        found = true;
      } else {
        button.removeAttribute('selected');
      }
    });
  if (!found) {
    if (reason != null) {
      customReasonInput.value = reason;
      customReasonButton.setAttribute('selected', '');
    }
  }
}

function requestNotIgnore() {
  void sendRequestToServer("POST", "query=unignore_address&street=" + streetName + "&housenumber=" + housenumber)

  selectedAddress.removeAttribute('ignored');
  selectedAddress.removeAttribute('reason');
  selectIgnoreReason();
}


// Keep the tag names as short as possible, to keep document size minimal

class AddressMatch extends HTMLElement {
  constructor() {
    // Always call super first in constructor
    super();
    this.classList.add("address");
    if (this.getAttribute("f") === "True") {
      this.classList.add("farFromReference");
    }
  }
}
customElements.define('a-i', AddressMatch);  // "a-i" == address identical

class AddressMissing extends HTMLElement {
  constructor() {
    // Always call super first in constructor
    super();
    this.classList.add("address");
  }
}
customElements.define('a-m', AddressMissing);

class AddressSurplus extends HTMLElement {
  constructor() {
    // Always call super first in constructor
    super();
    this.classList.add("address");
  }
}
customElements.define('a-s', AddressSurplus);

document.getElementById('matches').checked = true;
document.getElementById('missing').checked = true;
document.getElementById('surplus').checked = true;

const hiddenRowsStyle = document.createElement('style');
updateHiddenRows();
document.body.appendChild(hiddenRowsStyle);

columnSwitches = {}
function toggleColumn(toggleCheckbox) {
  const columnClass = toggleCheckbox.id;
  if (!toggleCheckbox.checked) {
    const sheet = document.createElement('style');
    sheet.innerHTML = "td." + columnClass + ",th." + columnClass + " { display: none; } ";
    document.body.appendChild(sheet);
    columnSwitches[columnClass] = sheet;
  } else if (columnSwitches[columnClass] != null) {
    const sheet = columnSwitches[columnClass];
    sheet.parentElement.removeChild(sheet);
  }
  updateHiddenRows();
}

function updateHiddenRows() {
  hiddenRowsStyle.innerHTML =
          "tr" + ['matches', 'missing', 'surplus'].map((key, index) => document.getElementById(key).checked ? ":has(td:nth-child(" + (index + 2) + "):empty)" : "").join("")
          + " { display: none; }";
  console.log(hiddenRowsStyle.innerHTML);
}

async function triggerUpdate(fetch) {
  await sendRequestToServer("POST", "query=update&fetch=" + !!fetch);
  window.location.reload(true);
}

if (!allowImport) {
  linkAddNoteInOsmOrg.setAttribute('disabled', '');
  linkAddInJosm.setAttribute('disabled', '');
}
