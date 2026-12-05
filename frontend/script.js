/* ================================
   PASSWORD VISIBILITY
================================ */

function togglePassword(inputId, button) {

    const input = document.getElementById(inputId);

    if (input.type === "password") {

        input.type = "text";
        button.textContent = "🙈";

    } else {

        input.type = "password";
        button.textContent = "👁";

    }
}


/* ================================
   SIGN UP
================================ */

const signupForm = document.getElementById("signupForm");

if (signupForm) {

    signupForm.addEventListener("submit", function (event) {

        event.preventDefault();

        const name =
            document.getElementById("signupName").value.trim();

        const email =
            document.getElementById("signupEmail").value.trim();

        const password =
            document.getElementById("signupPassword").value;

        const confirmPassword =
            document.getElementById("confirmPassword").value;

        const terms =
            document.getElementById("terms").checked;


        /* PASSWORD CHECK */

        if (password.length < 6) {

            alert("Password must contain at least 6 characters.");

            return;
        }


        /* CONFIRM PASSWORD */

        if (password !== confirmPassword) {

            alert("Passwords do not match.");

            return;
        }


        /* TERMS */

        if (!terms) {

            alert("Please accept the Terms & Conditions.");

            return;
        }


        /* CHECK EXISTING ACCOUNT */

        const existingUser =
            JSON.parse(localStorage.getItem("vpUser"));


        if (existingUser &&
            existingUser.email === email) {

            alert("An account with this email already exists.");

            return;
        }


        /* SAVE USER */

        const user = {

            name: name,
            email: email,
            password: password

        };


        localStorage.setItem(
            "vpUser",
            JSON.stringify(user)
        );


        alert(
            "Account created successfully! Please sign in."
        );


        window.location.href = "index.html";

    });

}


/* ================================
   SIGN IN
================================ */

const loginForm =
    document.getElementById("loginForm");

if (loginForm) {

    loginForm.addEventListener("submit", function (event) {

        event.preventDefault();


        const email =
            document.getElementById("loginEmail").value.trim();

        const password =
            document.getElementById("loginPassword").value;


        const storedUser =
            JSON.parse(localStorage.getItem("vpUser"));


        /* NO ACCOUNT */

        if (!storedUser) {

            alert(
                "No account found. Please create an account first."
            );

            return;
        }


        /* CHECK LOGIN */

        if (
            email === storedUser.email &&
            password === storedUser.password
        ) {

            localStorage.setItem(
                "vpLoggedIn",
                "true"
            );


            localStorage.setItem(
                "vpCurrentUser",
                JSON.stringify({
                    name: storedUser.name,
                    email: storedUser.email
                })
            );


            window.location.href =
                "dashboard.html";

        } else {

            alert(
                "Invalid email or password."
            );

        }

    });

}


/* ================================
   FORGOT PASSWORD
================================ */

function forgotPassword() {

    alert(
        "Password recovery will be added when we connect the backend."
    );

}